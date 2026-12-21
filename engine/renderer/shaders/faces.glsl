// V2 expressions share the sculpt's local coordinates, including on winter costumes.
vec3 toonFace(vec2 p,vec3 c){
    bool happy=mood==7, shock=mood==8, angry=mood==9, sweat=mood==10;
    bool smirk=mood==11, crying=mood==12, worried=mood==13, proud=mood==14;
    bool dizzy=mood==15, wide=mood==16, talking=mood==17, thinking=mood==18;
    vec3 pen=palette[slot+7], lips=palette[slot+8], water=vec3(.21,.78,1.);
    vec2 q=vec2(abs(p.x),p.y), e=q-vec2(.148,-.046);
    float side=sign(p.x);
    float slope=angry?.56:(worried||crying||sweat)?-.42:smirk?.28*side:.04;
    float brow=(shock||wide)?.106:.074;
    if(smirk||thinking)brow+=.031*side;
    if(bar(q,vec2(.074,brow-.074*slope),vec2(.218,brow+.070*slope))<.015)c=pen;

    if(dizzy){
        float spiral=length(e)*15.-atan(e.y,e.x)/6.283185;
        if(length(e)<.104&&abs(fract(spiral)-.5)<.185)c=pen;
    }else if(happy||proud||crying){
        float curve=happy?5.4:proud?-1.9:-4.6;
        if(abs(e.x)<.077&&abs(e.y+curve*sq(e.x))<.017)c=pen;
        if(crying&&e.y<.005&&e.y>-.239&&abs(e.x-.012*sin(34.*p.y))<.031)
            c=abs(e.x)<.009?vec3(.8,1.,1.):water;
    }else{
        float r=wide||shock?.105:.084;
        float lid=e.y-(angry?.022+.52*e.x:smirk?.026+.16*side*e.x:.15);
        if(length(e)<r&&lid<.012)c=pen;
        if(length(e)<r-.014&&lid<-.009){
            c=vec3(1.);
            vec2 pupil=e-vec2((thinking?.036:smirk?-.023:0.)*side,thinking?.032:-.006);
            if(length(pupil)<(shock?.024:wide?.053:.042))c=pen;
            if(!shock&&length(pupil-vec2(-.012*side,.016))<.012)c=vec3(1.);
        }
    }
    if(sweat&&p.x>.23){
        vec2 d=p-vec2(.314,.008+.012*sin(8.*tm));
        float drop=length(d*vec2(1.,.63))+.27*d.y;
        if(drop<.051)c=pen;
        if(drop<.042)c=water;
        if(length(d+vec2(.015,.017))<.012)c=vec3(1.);
    }

    vec2 mouth=p+vec2(0.,.238);
    if(happy||crying||shock||talking){
        float height=talking?.058+.031*sin(tm*26.):.093;
        vec2 ellipse=mouth/vec2(shock?.074:talking?.093:.133,height);
        if(happy)ellipse.y+=.34;
        if(length(ellipse)<1.&&(!happy||ellipse.y<.62)){
            c=lips;
            if(length(ellipse)<.81){
                if(ellipse.y<-.35)c=vec3(1.,.35,.39);
                if(!shock&&ellipse.y>.17)c=vec3(1.);
            }
        }
    }else if(thinking){
        if(bar(p,vec2(.008,-.227),vec2(.101,-.201))<.016)c=lips;
    }else{
        float y=smirk?.37*p.x+1.6*sq(p.x):proud?3.7*sq(p.x):wide?0.:-2.6*sq(p.x);
        if(dizzy||sweat)y=.018*sin(65.*p.x);
        if(q.x<(wide?.048:.108)&&abs(mouth.y-y)<.015)c=lips;
    }
    return c;
}
