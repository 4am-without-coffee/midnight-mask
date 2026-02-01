#version 330 core

in vec2 fragTexCoord;
in vec4 fragColor;
out vec4 finalColor;

// Uniforms
uniform sampler2D texture0;      // The scene texture
uniform vec2 resolution;         // Screen resolution
uniform float time;              // Elapsed time
uniform float bloomIntensity;    // Bloom strength (0.1 - 0.5)
uniform float particleIntensity; // Particle visibility (0.0 - 1.0)
uniform float cameraX;           // Camera X position in world

// Simple hash for pseudo-random
float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// God rays / Light shafts from sun position (world-space)
float godRays(vec2 worldUV, vec2 sunPos, float t) {
    vec2 delta = worldUV - sunPos;
    float dist = length(delta);
    
    // Angle from sun (fixed, no deformation)
    float angle = atan(delta.y, delta.x);
    
    // Create ray pattern - multiple rays at different angles
    float rayCount = 8.0;
    float rayAngle = angle * rayCount / 3.14159;
    
    // Pixelated ray pattern (fixed shape)
    float rayPattern = abs(sin(rayAngle * 3.14159));
    rayPattern = step(0.7, rayPattern);
    
    // Fade with distance from sun
    float distFade = 1.0 - smoothstep(0.0, 2.0, dist);
    distFade = pow(distFade, 1.5);
    
    // Subtle intensity flicker per ray (like dust passing through)
    float flicker = sin(t * 0.8 + angle * 5.0) * 0.12 + 0.88;
    
    // Overall slow pulse
    float pulse = sin(t * 0.3) * 0.05 + 0.95;
    
    float rays = rayPattern * distFade * flicker * pulse;
    
    return rays;
}

// Single-pixel dust particles (world-space, very sparse)
float dustParticles(vec2 worldUV, float t, vec2 res) {
    // World pixel coordinates
    vec2 worldPixel = floor(worldUV * res);
    
    // Large grid for sparse distribution
    vec2 gridSize = vec2(40.0, 30.0);  // Very sparse
    vec2 cell = floor(worldPixel / gridSize);
    float cellHash = hash(cell);
    
    // Only 8% of cells have a particle
    if (cellHash > 0.92) {
        // Particle position within cell (animated)
        float drift = mod(t * 0.1 + cellHash * 20.0, 1.0);
        vec2 particleInCell = vec2(
            fract(cellHash * 7.3) * gridSize.x,
            drift * gridSize.y + sin(t * 0.2 + cellHash * 6.28) * 2.0
        );
        
        vec2 particleWorldPixel = cell * gridSize + particleInCell;
        
        // Check if THIS pixel is the particle (1 pixel size)
        if (floor(particleWorldPixel.x) == worldPixel.x && 
            floor(particleWorldPixel.y) == worldPixel.y) {
            float fade = sin(drift * 3.14159);
            return fade;
        }
    }
    
    return 0.0;
}

// Subtle bloom - just slight glow on bright areas
vec3 subtleBloom(sampler2D tex, vec2 uv, vec2 pixelSize) {
    vec3 color = vec3(0.0);
    
    color += texture(tex, uv + vec2(-1.0, 0.0) * pixelSize).rgb;
    color += texture(tex, uv + vec2(1.0, 0.0) * pixelSize).rgb;
    color += texture(tex, uv + vec2(0.0, -1.0) * pixelSize).rgb;
    color += texture(tex, uv + vec2(0.0, 1.0) * pixelSize).rgb;
    
    return color * 0.25;
}

void main() {
    vec2 uv = fragTexCoord;
    vec2 pixelSize = 1.0 / resolution;
    
    // Convert to world coordinates (add camera offset)
    vec2 worldUV = uv;
    worldUV.x += cameraX / resolution.x;
    
    // Snap to pixel grid
    vec2 pixelUV = floor(uv * resolution) / resolution;
    vec2 worldPixelUV = floor(worldUV * resolution) / resolution;
    
    // Sample the scene
    vec4 sceneColor = texture(texture0, uv) * fragColor;
    vec3 color = sceneColor.rgb;
    
    // === SUBTLE BLOOM (pixel-art friendly) ===
    vec3 neighbors = subtleBloom(texture0, uv, pixelSize);
    float brightness = dot(neighbors, vec3(0.299, 0.587, 0.114));
    
    if (brightness > 0.6) {
        color += (neighbors - color) * bloomIntensity * 0.3;
    }
    
    // === GOD RAYS (fixed in world space) ===
    vec2 sunWorldPos = vec2(1.5, -0.3);  // Sun far top-right in world
    float rays = godRays(worldPixelUV, sunWorldPos, time);
    
    // Warm golden ray color
    vec3 rayColor = vec3(1.0, 0.92, 0.7);
    
    // Add light to everything under rays (additive, like before)
    color += rayColor * rays * bloomIntensity * 0.2;
    
    // === DUST PARTICLES (1 pixel each, world-space) ===
    float dust = dustParticles(worldUV, time, resolution);
    
    // Dust brighter in ray areas
    float dustBrightness = 1.0 + rays * 1.5;
    vec3 dustColor = vec3(1.0, 0.95, 0.85);
    color += dustColor * dust * dustBrightness * particleIntensity * 0.4;
    
    // === SUN GLOW (fixed in world) ===
    float sunDist = distance(worldPixelUV, sunWorldPos);
    float sunGlow = 1.0 - smoothstep(0.0, 1.0, sunDist);
    sunGlow = pow(sunGlow, 2.0);
    color += rayColor * sunGlow * bloomIntensity * 0.1;
    
    finalColor = vec4(color, sceneColor.a);
}
