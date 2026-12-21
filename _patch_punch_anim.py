path='index.html'
text=open(path,'r',encoding='utf-8').read()
old = """      // fighters in profile (stylized close-up)
      const lPush = -Math.sin(t*2.2)*2 - Math.min(c.exchange,12)*0.6;
      const rPush =  Math.sin(t*2.2)*2 + Math.min(c.exchange,12)*0.6;
      const tremor = Math.sin(t*30)*1.2;
      // left body
      ctx.save();
      ctx.translate(-118 + lPush, 20);
      ctx.fillStyle = '#2a3342'; ctx.fillRect(-18, 58, 22, 8); ctx.fillRect(8, 58, 22, 8);
      ctx.strokeStyle = '#1f2a38'; ctx.lineWidth = 9; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(-8, 14); ctx.lineTo(-24, 58); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(18, 14); ctx.lineTo(30, 58); ctx.stroke();
      ctx.fillStyle = '#1f65d8'; roundRectFill(ctx, -20, -14, 50, 34, 8);
      ctx.fillStyle = '#4fa0ff'; ctx.fillRect(-20,-14,50,6);
      ctx.fillStyle = '#e8c39a'; roundRectFill(ctx, -8, -62, 30, 28, 8);
      ctx.fillStyle = '#2b2f3a'; ctx.fillRect(-8,-62,30,7);
      ctx.fillStyle = '#203040'; ctx.fillRect(14,-52,4,3);
      ctx.fillStyle = '#8a4a3a'; ctx.fillRect(12,-42,10,2);
      ctx.strokeStyle = 'rgba(80,30,20,0.45)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(10,-46); ctx.lineTo(16,-48); ctx.stroke();
      // back arm
      ctx.strokeStyle = '#d8a878'; ctx.lineWidth = 11; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(20, -2); ctx.quadraticCurveTo(56, 8, reach+72, 2); ctx.stroke();
      // punching arm
      ctx.strokeStyle = '#f0d2b0'; ctx.lineWidth = 12;
      ctx.beginPath(); ctx.moveTo(20, 10); ctx.quadraticCurveTo(60, 18, reach+78, 2 + tremor); ctx.stroke();
      // glove
      ctx.fillStyle = '#2f79ff'; roundRectFill(ctx, reach+70, -10, 34, 28, 7);
      ctx.fillStyle = '#7dc0ff'; ctx.fillRect(reach+70, -10, 34, 5);
      ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(reach+78, -4, 6, 14);
      ctx.restore();

      // right body
      ctx.save();
      ctx.translate(118 + rPush, 20);
      ctx.fillStyle = '#2a3342'; ctx.fillRect(-4, 58, 22, 8); ctx.fillRect(-30, 58, 22, 8);
      ctx.strokeStyle = '#1f2a38'; ctx.lineWidth = 9; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(8, 14); ctx.lineTo(24, 58); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-18, 14); ctx.lineTo(-30, 58); ctx.stroke();
      ctx.fillStyle = '#d84552'; roundRectFill(ctx, -30, -14, 50, 34, 8);
      ctx.fillStyle = '#ff7b86'; ctx.fillRect(-30,-14,50,6);
      ctx.fillStyle = '#e8c39a'; roundRectFill(ctx, -22, -62, 30, 28, 8);
      ctx.fillStyle = '#2b2f3a'; ctx.fillRect(-22,-62,30,7);
      ctx.fillStyle = '#203040'; ctx.fillRect(-18,-52,4,3);
      ctx.fillStyle = '#8a4a3a'; ctx.fillRect(-22,-42,10,2);
      ctx.strokeStyle = 'rgba(80,30,20,0.45)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(-20,-46); ctx.lineTo(-14,-48); ctx.stroke();
      // back arm
      ctx.strokeStyle = '#d8a878'; ctx.lineWidth = 11; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(-20, -2); ctx.quadraticCurveTo(-56, 8, -reach-72, 2); ctx.stroke();
      // punching arm
      ctx.strokeStyle = '#f0d2b0'; ctx.lineWidth = 12;
      ctx.beginPath(); ctx.moveTo(-20, 10); ctx.quadraticCurveTo(-60, 18, -reach-78, 2 - tremor); ctx.stroke();
      // glove
      ctx.fillStyle = '#ff4b57'; roundRectFill(ctx, -reach-104, -10, 34, 28, 7);
      ctx.fillStyle = '#ff9ca8'; ctx.fillRect(-reach-104, -10, 34, 5);
      ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(-reach-96, -4, 6, 14);
      ctx.restore();"""
new = r"""      // fighters in profile (stylized close-up) - ANIMADO / SINCRONIZADO COM MOVIMENTO REAL
      const exch = c.exchange || 0;
      const lAtk = Math.sin(t*2.4);                 // -1..1 ciclo de soco P1
      const rAtk = Math.sin(t*2.4 + Math.PI*0.85);  // alternado P2
      const lHit = Math.max(0, lAtk);
      const rHit = Math.max(0, rAtk);
      const lPush = -Math.sin(t*2.2)*2 - Math.min(exch,12)*0.6 - lHit*6 + rHit*3;
      const rPush =  Math.sin(t*2.2)*2 + Math.min(exch,12)*0.6 + rHit*6 - lHit*3;
      const tremor = Math.sin(t*30)* (1.2 + exch*0.03);
      const bodyBobL = Math.sin(t*4.2)*2.2;
      const bodyBobR = Math.sin(t*4.2 + 0.8)*2.2;
      const leanL = -0.06 - lHit*0.08 + rHit*0.03;
      const leanR =  0.06 + rHit*0.08 - lHit*0.03;
      const stepL = Math.sin(t*5.0) * 3.5;
      const stepR = Math.sin(t*5.0 + Math.PI) * 3.5;

      // afterimages / rastro de movimento
      ctx.save();
      ctx.globalAlpha = 0.08 + pulse*0.06;
      for (let ghost=2; ghost>=1; ghost--) {
        const gx = ghost*10;
        ctx.fillStyle = '#7dc0ff';
        ctx.fillRect(-118 + lPush - gx + reach*0.4, 20 - 8 + bodyBobL, 18, 10);
        ctx.fillStyle = '#ff9ca8';
        ctx.fillRect(118 + rPush + gx - reach*0.4 - 18, 20 - 8 + bodyBobR, 18, 10);
      }
      ctx.restore();

      // poeira dos pés / chão reagindo ao movimento
      ctx.save();
      ctx.globalAlpha = 0.22 + pulse*0.18;
      for (let i=0;i<7;i++){
        const dx = -130 + i*42 + Math.sin(t*3+i)*10;
        const dy = 88 - Math.abs(Math.sin(t*2.4+i))*8;
        ctx.fillStyle = i%2? '#d8ccb8':'#bfae98';
        ctx.fillRect(dx, dy, 8 - (i%3)*2, 3);
      }
      ctx.restore();

      // left body
      ctx.save();
      ctx.translate(-118 + lPush + stepL*0.2, 20 + bodyBobL*0.25);
      ctx.rotate(leanL);
      // pernas em passada (movimento real)
      const lLegA = Math.sin(t*5.0) * 8;
      const lLegB = Math.sin(t*5.0 + Math.PI) * 8;
      ctx.fillStyle = '#2a3342'; ctx.fillRect(-18 + lLegA*0.2, 58, 22, 8); ctx.fillRect(8 + lLegB*0.2, 58, 22, 8);
      ctx.strokeStyle = '#1f2a38'; ctx.lineWidth = 9; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(-8, 14); ctx.lineTo(-24 + lLegA, 58); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(18, 14); ctx.lineTo(30 + lLegB, 58); ctx.stroke();
      // tronco com torção de golpe
      ctx.save();
      ctx.translate(0, 0);
      ctx.rotate(-lHit*0.05);
      ctx.fillStyle = '#1f65d8'; roundRectFill(ctx, -20, -14, 50, 34, 8);
      ctx.fillStyle = '#4fa0ff'; ctx.fillRect(-20,-14,50,6);
      // ombro/deltóide
      ctx.fillStyle = '#2f79ff'; ctx.beginPath(); ctx.ellipse(30,-2,8,9,0,0,Math.PI*2); ctx.fill();
      // cabeça reage ao impacto
      const lHeadJolt = (c.shakePulse||0)>0 ? Math.sin(t*18)*1.5 : Math.sin(t*3)*0.6;
      ctx.save(); ctx.translate(lHeadJolt, Math.abs(Math.sin(t*2))*0.6);
      ctx.fillStyle = '#e8c39a'; roundRectFill(ctx, -8, -62, 30, 28, 8);
      ctx.fillStyle = '#2b2f3a'; ctx.fillRect(-8,-62,30,7);
      ctx.fillStyle = '#203040'; ctx.fillRect(14,-52,4,3);
      ctx.fillStyle = '#8a4a3a'; ctx.fillRect(12,-42,10,2);
      ctx.strokeStyle = 'rgba(80,30,20,0.45)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(10,-46); ctx.lineTo(16,-48); ctx.stroke();
      // boca/respiração de esforço
      ctx.fillStyle = 'rgba(90,30,30,0.55)'; ctx.fillRect(17,-39,4,2 + (lHit>0.6?1:0));
      ctx.restore();
      ctx.restore();

      // back arm (guarda/movimento)
      const lGuard = 18 + (1-lHit)*16;
      ctx.strokeStyle = '#d8a878'; ctx.lineWidth = 11; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(18, -2); ctx.quadraticCurveTo(46, -8 + (1-lHit)*8, 44 + lGuard, 16 - lHit*10); ctx.stroke();
      ctx.fillStyle = '#2a6be0'; roundRectFill(ctx, 38 + lGuard, 4 - lHit*10, 22, 18, 6);

      // punching arm (alternando extensão)
      const lReach = reach * (0.35 + lHit*0.85);
      ctx.strokeStyle = '#f0d2b0'; ctx.lineWidth = 12;
      ctx.beginPath(); ctx.moveTo(20, 10); ctx.quadraticCurveTo(58, 16 - lHit*4, 62 + lReach, 2 + tremor*0.5 - lHit*3); ctx.stroke();
      // antebraço / wrap
      ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth=5;
      ctx.beginPath(); ctx.moveTo(48, 12-lHit*2); ctx.lineTo(58 + lReach*0.7, 4-lHit*2); ctx.stroke();
      // glove
      ctx.fillStyle = '#2f79ff'; roundRectFill(ctx, 54 + lReach, -10 - lHit*2, 34, 28, 7);
      ctx.fillStyle = '#7dc0ff'; ctx.fillRect(54 + lReach, -10 - lHit*2, 34, 5);
      ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(62 + lReach, -4 - lHit*2, 6, 14);
      // luva trail no soco
      if (lHit > 0.55) {
        
