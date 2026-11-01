import json
from datetime import date
from pathlib import Path
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import JsonResponse, HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_GET, require_POST
from .models import Game, Profile
from django.conf import settings


def age(birthdate):
    today = date.today()
    return today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))

def viewer(request):
    if not request.user.is_authenticated:
        return None
    profile = Profile.objects.filter(user=request.user).first()
    return {'username': request.user.username, 'age': age(profile.birthdate) if profile else 0}

@ensure_csrf_cookie
def shell(request, page='home', game_id=0):
    return render(request,'index.html',{
        'games_data': [g.as_dict() for g in Game.objects.all().order_by('-score','id')],
        'viewer_data': viewer(request), 'page': page, 'game_id': game_id,
    })

def home(request):
    return shell(request)

def detail(request, pk):
    get_object_or_404(Game, pk=pk)
    return shell(request,'detail',pk)

def allowed(request, game):
    if game.rating_level < 12:
        return True, ''
    current = viewer(request)
    if current is None:
        return False, '此遊戲需先註冊並登入符合年齡的會員。'
    if current['age'] < game.rating_level:
        return False, f'會員登記年齡未達 {game.rating_level} 歲，無法進入。'
    return True, ''

def play(request, pk):
    game = get_object_or_404(Game, pk=pk)
    granted, message = allowed(request,game)
    if not granted:
        return HttpResponseForbidden(f'無法遊玩：{message}　請返回首頁。')
    return shell(request,'play',pk)

@xframe_options_sameorigin
def game_frame(request, pk):
    game = get_object_or_404(Game, pk=pk)
    granted, message = allowed(request,game)
    if not granted:
        return HttpResponseForbidden(message)
    # 只開放專案內的三款遊戲，避免由資料庫路徑讀取其他檔案。
    allowed_filenames = {'2048.html', 'ice_and_fire.html', 'rolling_ball.html'}
    if game.game_file not in allowed_filenames:
        return HttpResponse('尚未提供可遊玩檔案', status=404)
    file = settings.BASE_DIR / 'games_assets' / game.game_file
    if not file.is_file(): return HttpResponse('找不到遊戲檔案', status=404)
    return HttpResponse(file.read_text(encoding='utf8'),content_type='text/html; charset=utf-8')

@require_GET
def api_games(request):
    games = Game.objects.all()
    if q := request.GET.get('q','').strip():
        games = games.filter(Q(title__icontains=q)|Q(en_title__icontains=q)|Q(tags__icontains=q))
    if c := request.GET.get('category','').strip():
        if c != '全部': games = games.filter(category=c)
    if request.GET.get('sort') == 'age':
        games = games.order_by('rating_level','-score')
    else:
        games = games.order_by('-score')
    return JsonResponse({'games':[g.as_dict() for g in games]})

@require_GET
def api_access(request,pk):
    game = get_object_or_404(Game,pk=pk)
    granted, message = allowed(request,game)
    return JsonResponse({'allowed':granted,'error':message},status=200 if granted else 403)

def parse_json(request):
    try: return json.loads(request.body.decode('utf8'))
    except (UnicodeError,ValueError): return None

@require_POST
def api_register(request):
    data = parse_json(request)
    if not isinstance(data,dict): return JsonResponse({'error':'資料格式錯誤'},status=400)
    username = str(data.get('username','')).strip()
    email = str(data.get('email','')).strip()
    password = str(data.get('password',''))
    birthdate = str(data.get('birthdate','')).strip()
    if not username or not email or not birthdate:
        return JsonResponse({'error':'請填寫帳號、Email 與出生年月日'},status=400)
    try:
        dob = date.fromisoformat(birthdate)
        if dob > date.today() or dob.year < 1900:
            return JsonResponse({'error':'出生日期不合理'},status=400)
    except ValueError:
        return JsonResponse({'error':'出生日期格式錯誤'},status=400)
    if '@' not in email or '.' not in email.split('@')[-1]:
        return JsonResponse({'error':'Email 格式不正確'},status=400)
    try:
        validate_password(password, user=User(username=username, email=email))
    except ValidationError as e:
        return JsonResponse({'error':'；'.join(e.messages)},status=400)
    if User.objects.filter(username=username).exists():
        return JsonResponse({'error':'帳號已被使用'},status=400)
    try:
        with transaction.atomic():
            user = User.objects.create_user(username=username,email=email,password=password)
            Profile.objects.create(user=user,birthdate=dob)
    except (IntegrityError, ValueError):
        return JsonResponse({'error':'帳號建立失敗，請換一組帳號'},status=400)
    login(request,user)
    return JsonResponse({'user':viewer(request)})

@require_POST
def api_login(request):
    data = parse_json(request)
    if not isinstance(data,dict): return JsonResponse({'error':'資料格式錯誤'},status=400)
    user = authenticate(request,username=data.get('username',''),password=data.get('password',''))
    if user is None: return JsonResponse({'error':'帳號或密碼錯誤'},status=400)
    login(request,user)
    return JsonResponse({'user':viewer(request)})

@require_POST
def api_logout(request):
    logout(request)
    return JsonResponse({'ok':True})
