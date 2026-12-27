#version 330
uniform sampler2D picture;
uniform float time, gain, focus;
in vec2 uv;
out vec4 color;
float hash(float a){return fract(sin(a*73.21)*15843.173);}
void main(){
    float center=mix(.70,.55,smoothstep(-.50,.35,time));
    float local=1.-smoothstep(.07,.39,length((uv-vec2(center,.63))*vec2(1.35,.78)));
    float strength=gain*mix(1.,.22+.78*local,focus);
    float tick=floor(time*22.);
    float row=floor(uv.y*43.);
    float n=hash(row+tick*59.);
    float tear=step(.79,n)*(n-.87)*.65;
    float sync=exp(-abs(uv.y-fract(time*1.83)) * 68.);
    float offset=strength*(tear+.035*sync+.003*sin(uv.y*46.+tick));
    vec2 q=clamp(uv+vec2(offset,0.),.001,.999);
    float shift=strength*(.003+.009*step(.72,n)+.01*sync);
    vec3 c=texture(picture,q).rgb;
    c.r=texture(picture,q+vec2(shift,0.)).r;
    c.b=texture(picture,q-vec2(shift,0.)).b;
    float scan=sin(gl_FragCoord.y*2.09);
    c*=1.+strength*(.12*scan-.17);
    float grain=hash(floor(uv.x*340.)+tick+floor(uv.y*260.)*411.);
    c+=strength*(grain-.4)*(.065+.29*sync+.13*step(.96,n))*vec3(.67,.84,1.);
    color=vec4(c,1.);
}
