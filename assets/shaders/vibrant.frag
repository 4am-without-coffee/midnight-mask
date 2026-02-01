#version 330 core

in vec2 fragTexCoord;
in vec4 fragColor;
out vec4 finalColor;

// Uniforms
uniform sampler2D texture0;      // The scene texture
uniform vec2 resolution;         // Screen resolution
uniform float time;              // Elapsed time for subtle animation
uniform float intensity;         // How strong the effect is (0.0 - 1.0)

void main() {
    vec2 uv = fragTexCoord;
    
    // Sample the scene
    vec4 sceneColor = texture(texture0, uv) * fragColor;
    
    // Saturation boost
    float gray = dot(sceneColor.rgb, vec3(0.299, 0.587, 0.114));
    vec3 saturated = mix(vec3(gray), sceneColor.rgb, 1.0 + intensity * 0.3);
    
    // Contrast boost
    vec3 contrasted = (saturated - 0.5) * (1.0 + intensity * 0.2) + 0.5;
    
    // Warm sunlight tint (subtle)
    vec3 warmTint = vec3(1.05, 1.02, 0.95);
    vec3 final = contrasted * warmTint;
    
    // Subtle brightness boost in center (sun effect)
    vec2 center = uv - 0.5;
    float vignette = 1.0 - length(center) * 0.3 * intensity;
    final *= 1.0 + (vignette - 1.0) * 0.5;
    
    // Clamp
    finalColor = vec4(clamp(final, 0.0, 1.0), sceneColor.a);
}
