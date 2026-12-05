(()=>{
 const data=JSON.parse(document.getElementById('analytics-data').textContent);
 function render(id,d,type,series){
   const host=document.getElementById(id);
   if(!d.labels.length){host.textContent='尚無資料';return;}
   const table=document.createElement('table');table.className='chart-table';
   const add=(row,values,tag)=>{values.forEach(v=>{const c=document.createElement(tag);c.textContent=v;row.append(c);});};
   const header=table.createTHead().insertRow();add(header,['項目',...series.map(s=>s.label)],'th');
   const body=table.createTBody();d.labels.forEach((label,i)=>add(body.insertRow(),[label,...series.map(s=>s.data[i])],'td'));
   if(window.Chart){const frame=document.createElement('div');frame.className='chart-frame';const canvas=document.createElement('canvas');frame.append(canvas);host.append(frame);const color=getComputedStyle(document.body).color;new Chart(canvas,{type,data:{labels:d.labels,datasets:series},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color}}},scales:{x:{ticks:{color}},y:{beginAtZero:true,ticks:{color}}}}});}
   else{const p=document.createElement('p');p.textContent='圖表套件未載入，以下保留完整統計數值。';host.append(p);}
   host.append(table);
 }
 const ds=(label,data,color)=>({label,data,backgroundColor:color,borderColor:color,tension:.2});
 render('chartDaily',data.daily,'line',[ds('事件數',data.daily.values,'#38bdf8')]);
 render('chartTypes',data.types,'bar',[ds('事件數',data.types.values,'#6366f1')]);
 render('chartPages',data.pages,'bar',[ds('事件數',data.pages.values,'#0ea5e9')]);
 render('chartDuration',data.duration,'bar',[ds('平均秒數',data.duration.values,'#14b8a6')]);
 render('chartFeedback',data.feedback,'bar',[ds('按讚',data.feedback.likes,'#16a34a'),ds('倒讚',data.feedback.dislikes,'#ef4444')]);
})();
