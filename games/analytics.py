from collections import Counter, defaultdict
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import admin
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_POST
from .models import UIEvent, Feedback
from .views import parse_json
import re

PAGES = {'home', 'detail', 'play'}
EVENTS = {'page_view', 'nav_click', 'button_click', 'search', 'filter_change', 'chart_change', 'page_duration', 'form_invalid', 'form_validated'}
LABELS = {'home':'首頁／遊戲列表','detail':'遊戲詳情','play':'遊玩頁'}
EVENT_LABELS = {'page_view':'進入頁面','nav_click':'導覽點擊','button_click':'功能點擊','search':'搜尋','filter_change':'篩選／排序','chart_change':'圖表切換','page_duration':'可見時間','form_invalid':'表單驗證失敗','form_validated':'表單驗證通過'}

def error(message):
    return JsonResponse({'success': False, 'error': message}, status=400)

def short_id(value, max_len=100):
    return isinstance(value, str) and len(value) <= max_len and bool(re.fullmatch(r'[A-Za-z0-9_\-]*', value))

@require_POST
def receive_event(request):
    item = parse_json(request)
    if not isinstance(item, dict): return error('JSON 格式錯誤')
    if any(k not in item for k in ('event_id','session_id','seq','event_type','page_id','occurred_at')): return error('缺少必填欄位')
    for key in ('event_id','session_id'):
        if not item[key] or not short_id(item[key]): return error('識別碼錯誤')
    if type(item['seq']) is not int or not 1 <= item['seq'] <= 2147483647: return error('seq 格式錯誤')
    if not isinstance(item['event_type'], str) or item['event_type'] not in EVENTS or not isinstance(item['page_id'], str) or item['page_id'] not in PAGES: return error('事件或頁面錯誤')
    try:
        dt = parse_datetime(item['occurred_at'])
        if dt is None or timezone.is_naive(dt): return error('時間須包含時區')
    except (TypeError, ValueError, OverflowError): return error('時間格式錯誤')
    for key,limit in [('target_id',100),('ui_version',50),('test_phase',50)]:
        if not short_id(item.get(key,''),limit): return error('附加識別欄位格式錯誤')
    raw = item.get('data',{})
    if not isinstance(raw,dict): return error('data 必須是物件')
    data = {}
    for key in ('game_id','keyword_length','result_count','visible_ms'):
        if key in raw:
            value=raw[key]
            if type(value) is not int or not 0 <= value <= 2147483647: return error('數值格式錯誤')
            data[key]=value
    for key,allowed in {'reason':{'hidden','pagehide','stop','export'}, 'field':{'auth','feedback'}, 'mode':{'login','register'}, 'rating':{'like','dislike'}, 'sort':{'score','rating'}, 'category':{'全部','休閒趣味','雙人同樂','動腦益智','射擊遊戲'}}.items():
        if key in raw and isinstance(raw[key],str) and raw[key] in allowed: data[key]=raw[key]
    if item['event_type']=='page_duration' and ('visible_ms' not in data or data['visible_ms'] <= 0): return error('缺少有效 visible_ms')
    event, created = UIEvent.objects.get_or_create(event_id=item['event_id'], defaults={
        'session_id':item['session_id'],'seq':item['seq'],'event_type':item['event_type'],'page_id':item['page_id'], 'occurred_at':dt,
        'target_id':item.get('target_id',''),'ui_version':item.get('ui_version',''),'test_phase':item.get('test_phase',''),'data':data,
    })
    if not created and (event.session_id != item['session_id'] or event.seq != item['seq'] or event.event_type != item['event_type'] or event.page_id != item['page_id'] or event.occurred_at != dt or event.data != data or event.target_id != item.get('target_id','') or event.ui_version != item.get('ui_version','') or event.test_phase != item.get('test_phase','')):
        return JsonResponse({'success':False,'error':'event_id 衝突'},status=409)
    return JsonResponse({'success':True,'id':event.pk,'event_id':event.event_id,'duplicate':not created})

@require_POST
def receive_feedback(request):
    item = parse_json(request)
    if not isinstance(item,dict): return error('JSON 格式錯誤')
    page,rating,comment = item.get('page_id'),item.get('rating'),item.get('comment')
    if not isinstance(page,str) or page not in PAGES or rating not in ('like','dislike'): return error('請選擇有效頁面及評價')
    if not isinstance(comment,str) or not 1 <= len(comment.strip()) <= 2000: return error('請填寫 1～2000 字意見')
    feedback = Feedback.objects.create(page_id=page,rating=rating,comment=comment.strip())
    return JsonResponse({'success':True,'id':feedback.pk})

@staff_member_required
def dashboard(request):
    events = UIEvent.objects.all()
    feedback = Feedback.objects.all()
    phase = request.GET.get('phase','all')
    if phase in ('peer_test','self_test'): events = events.filter(test_phase=phase)
    total=events.count(); sessions=events.values('session_id').distinct().count()
    likes=feedback.filter(rating='like').count(); dislikes=feedback.filter(rating='dislike').count()
    daily=list(events.annotate(day=TruncDate('occurred_at')).values('day').annotate(n=Count('id')).order_by('day'))
    types=list(events.values('event_type').annotate(n=Count('id')).order_by('-n','event_type'))
    pages=list(events.values('page_id').annotate(n=Count('id')).order_by('-n','page_id'))
    times=defaultdict(list)
    for page,data in events.filter(event_type='page_duration').values_list('page_id','data'):
        v=data.get('visible_ms') if isinstance(data,dict) else None
        if type(v) is int and v>0: times[page].append(v)
    avg={p:round(sum(v)/len(v)/1000,2) for p,v in times.items()}
    page_ratings=defaultdict(Counter)
    for row in feedback.values('page_id','rating').annotate(n=Count('id')): page_ratings[row['page_id']][row['rating']]=row['n']
    chart_data={'daily':{'labels':[str(r['day']) for r in daily],'values':[r['n'] for r in daily]},'types':{'labels':[EVENT_LABELS.get(r['event_type'],r['event_type']) for r in types],'values':[r['n'] for r in types]},'pages':{'labels':[LABELS.get(r['page_id'],r['page_id']) for r in pages],'values':[r['n'] for r in pages]},'duration':{'labels':[LABELS.get(p,p) for p in avg],'values':list(avg.values())},'feedback':{'labels':[LABELS.get(p,p) for p in sorted(page_ratings)],'likes':[page_ratings[p]['like'] for p in sorted(page_ratings)],'dislikes':[page_ratings[p]['dislike'] for p in sorted(page_ratings)]}}
    insights=[]
    if pages: insights.append(f"操作最多：{LABELS.get(pages[0]['page_id'],pages[0]['page_id'])}（{pages[0]['n']} 筆事件）。建議檢查主要任務入口，並以相同任務比較改版前後的操作步驟。")
    if avg:
        p=max(avg,key=avg.get); insights.append(f'平均可見區段最長：{LABELS.get(p,p)}（{avg[p]} 秒）。可能是閱讀或操作需求，也可能是卡關，須搭配回饋與任務測試。')
    if likes+dislikes: insights.append(f'整體按讚率 {likes/(likes+dislikes)*100:.1f}%（{likes}/{likes+dislikes}）。逐筆檢視倒讚原因後再提出改善。')
    if not insights: insights=['目前沒有足夠的實際紀錄，請先進行網站測試與回饋蒐集。']
    return render(request,'admin/dashboard.html',{**admin.site.each_context(request),'title':'iGamer 使用者行為分析','total':total,'sessions':sessions,'likes':likes,'dislikes':dislikes,'chart_data':chart_data,'insights':insights,'phase':phase,'duration_count':sum(map(len,times.values())),'recent_feedback':feedback.order_by('-created_at')[:20]})
