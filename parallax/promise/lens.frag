#version 330
uniform sampler2D plate;
uniform float blur;
in vec2 uv;
out vec4 frag;
void main(){
    vec4 centre=texture(plate,uv);
    vec3 sum=centre.rgb;
    float weight=1.;
    if(centre.a>.01){
        vec2 stepSize=vec2(blur*centre.a)/vec2(textureSize(plate,0));
        vec2 ray=vec2(1,0);
        for(int i=0;i<32;i++){
            ray=mat2(-.73737,.67549,-.67549,-.73737)*ray;
            vec4 tap=texture(plate,uv+ray*sqrt((float(i)+.5)/32.)*stepSize);
            // Keep the sharp foreground out of blurred city lights.
            float w=smoothstep(-.48,-.04,tap.a-centre.a);
            sum+=tap.rgb*w;
            weight+=w;
        }
    }
    frag=vec4(sum/weight,1.);
}
