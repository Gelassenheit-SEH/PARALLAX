#version 120
uniform int part;
varying vec3 p,base;
varying vec2 uv;
void main(){
    p=gl_Vertex.xyz;
    base=gl_Color.rgb;
    uv=gl_MultiTexCoord0.xy;
    vec4 view=gl_ModelViewMatrix*gl_Vertex;
    if(part==4) view.xy+=uv*.36;
    gl_Position=gl_ProjectionMatrix*view;
}
