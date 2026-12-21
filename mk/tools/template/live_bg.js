// LIVE BG: call liveBG(t) from render(t). Slow ken-burns + parallax drift on every .bgi, and golden dust on #dust canvas.
function liveBG(t){
 document.querySelectorAll('.bgi').forEach((el,i)=>{const s=1.08+0.035*Math.sin(t*0.21+i);const x=Math.sin(t*0.17+i*1.7)*14;const y=-((t*4)%40)+Math.cos(t*0.13+i)*8;el.style.transform=`translate(${x}px,${y}px) scale(${s})`;});
 const c=document.getElementById('dust');if(!c)return;const g=c.getContext('2d');g.clearRect(0,0,1080,1920);
 for(let k=0;k<70;k++){const sx=(Math.sin(k*91.7)*0.5+0.5)*1080,sy=(Math.sin(k*47.3)*0.5+0.5)*1920,sp=8+(k%7)*5,r=0.8+(k%5)*0.7;
  const x=(sx+Math.sin(t*0.6+k)*30)%1080,y=((sy-t*sp)%1920+1920)%1920,a=(0.25+0.35*(0.5+0.5*Math.sin(t*1.3+k*2.1)))*(r>2.5?0.6:1);
  const gr=g.createRadialGradient(x,y,0,x,y,r*4);gr.addColorStop(0,`rgba(255,200,120,${a})`);gr.addColorStop(1,'rgba(255,150,40,0)');g.fillStyle=gr;g.beginPath();g.arc(x,y,r*4,0,6.283);g.fill();}
}
// HTML: <canvas id="dust" width="1080" height="1920" style="position:absolute;inset:0;pointer-events:none;mix-blend-mode:screen;z-index:5"></canvas>
