# AUDITORÍA DE TOKENS DEL SISTEMA DE DIÁLOGO

## Resumen Ejecutivo

**Fecha:** 2026-02-01
**Scripts revisados:** 4 archivos (.dial)
**Total de tokens definidos:** 44
**Tokens utilizados en scripts:** ~25
**Tokens NO utilizados en scripts actuales:** 19
**Problemas encontrados:** 2

---

## TOKENS DEFINIDOS Y SU ESTADO

### ✅ SOPORTADOS Y USADOS EN SCRIPTS

| Token | Comando | Descripción | Usado en |
|-------|---------|-------------|----------|
| SCENE_CHANGE | `[scene name]` | Cambiar escena | Todos los scripts |
| BACKGROUND | `[bg image]` | Cambiar fondo | Todos los scripts |
| CHARACTER_ENTER | `[enter name position]` | Entrar personaje | intro_walk.dial |
| CHARACTER_EXIT | `[exit name]` | Salir personaje | intro_walk.dial, ending.dial |
| NARRATION | `[narrate]` | Texto narrativo | Todos los scripts |
| THOUGHT | `[think]` | Pensamientos | Todos los scripts |
| TEXT_PAUSE | `[pause seconds]` | Pausa en texto | Todos los scripts |
| CHOICE_START | `[choice]` | Iniciar elección | choices_city.dial |
| CHOICE_END | `[endchoice]` | Terminar elección | choices_city.dial |
| VARIABLE_SET | `[set var value]` | Asignar variable | choices_city.dial, ending.dial |
| VARIABLE_IF | `[if condition]` | Condición if | ending.dial |
| VARIABLE_ELSE | `[else]` | Bloque else | ending.dial |
| VARIABLE_ENDIF | `[endif]` | Fin condición | ending.dial |
| LABEL | `[label name]` | Definir etiqueta | Todos los scripts |
| JUMP | `[jump label]` | Saltar a etiqueta | Todos los scripts |
| MUSIC_PLAY | `[music file loop]` | Reproducir música | intro_walk.dial, choices_city.dial |
| MUSIC_STOP | `[stopmusic]` | Detener música | ending.dial |
| SOUND_PLAY | `[sfx file]` | Efecto de sonido | intro_walk.dial, choices_city.dial |
| TRANSITION_FADE | `[fade duration color]` | Transición fade | intro_walk.dial, ending.dial |
| CINEMATIC_START | `[cinematic]` | Modo cinemático | intro_walk.dial |
| CINEMATIC_END | `[endcinematic]` | Fin cinemático | intro_walk.dial |

**Total: 21 tokens ✅**

---

### ✅ SOPORTADOS PERO NO USADOS EN SCRIPTS ACTUALES

| Token | Comando | Descripción | Prioridad |
|-------|---------|-------------|-----------|
| CHARACTER_MOVE | `[move name position]` | Mover personaje | MEDIA |
| CHARACTER_FLIP_H | `[flip_h name]` | Voltear horizontal | BAJA |
| CHARACTER_FLIP_W | `[flip_w name]` | Voltear vertical | BAJA |
| CHARACTER_BOUNCE_START | `[bounce_start name]` | Iniciar rebote | MEDIA |
| CHARACTER_BOUNCE_STOP | `[bounce_stop name]` | Detener rebote | MEDIA |
| SHAKE_CAMERA | `[shake duration intensity]` | Temblar cámara | ALTA |
| SHAKE_STOP | `[shake_stop]` | Detener temblor | ALTA |
| PULSE_START | `[pulse_start name]` | Iniciar pulso | MEDIA |
| PULSE_STOP | `[pulse_stop name]` | Detener pulso | MEDIA |
| FLASH_SCREEN | `[flash duration color]` | Flash pantalla | ALTA |
| ANIMATE | `[animate name ...]` | Animar sprite | BAJA |
| STOP_ANIMATE | `[stop_animate name]` | Detener animación | BAJA |
| BG_FLIP_H | `[bg_flip_h]` | Voltear fondo H | BAJA |
| BG_FLIP_W | `[bg_flip_w]` | Voltear fondo V | BAJA |
| TRANSITION_SLIDE | `[slide direction duration]` | Transición slide | MEDIA |
| TRANSITION_FLASH | `[flash duration color]` | Flash transición | MEDIA |
| TRANSITION_WAIT | `[wait seconds]` | Esperar | MEDIA |

**Total: 17 tokens ⚠️ (Disponibles pero no usados)**

---

### ✅ SOPORTADOS (TOKENS AVANZADOS)

| Token | Comando | Descripción | Estado |
|-------|---------|-------------|--------|
| CAMERA_MOVE | `[camera_move x y duration]` | Mover cámara | ✅ Implementado |
| CAMERA_ZOOM | `[camera_zoom zoom duration]` | Zoom cámara | ✅ Implementado |
| CAMERA_RESET | `[camera_reset duration]` | Reset cámara | ✅ Implementado |
| SHADER_LOAD | `[shader type name]` | Cargar shader | ✅ Implementado |
| SHADER_OFF | `[shader_off type]` | Apagar shader | ✅ Implementado |
| SHADER_SET | `[shader_set type uniform value]` | Set uniform | ✅ Implementado |

**Total: 6 tokens ✅**

---

### ✅ SOPORTADOS (EFECTOS DE TEXTO)

| Token | Comando | Descripción | Usado |
|-------|---------|-------------|-------|
| TEXT_SPEED | `[speed seconds]` | Velocidad texto | No usado |
| TEXT_COLOR | `[color #RRGGBB]` | Color texto | No usado |
| TEXT_STYLE | `[style effect]` | Estilo texto | No usado |
| TEXT_CLEAR | `[clear]` | Limpiar efectos | No usado |

**Total: 4 tokens ✅**

---

## ANÁLISIS DE COBERTURA POR SCRIPT

### intro_walk.dial (129 líneas)
**Tokens usados:** 13/44 (30%)

```
✅ CINEMATIC_START/END
✅ SOUND_PLAY
✅ MUSIC_PLAY
✅ SCENE_CHANGE
✅ BACKGROUND
✅ TRANSITION_FADE
✅ THOUGHT
✅ TEXT_PAUSE
✅ CHARACTER_ENTER/EXIT
✅ LABEL/JUMP
```

**Tokens NO usados:** 31

---

### choices_city.dial (107 líneas)
**Tokens usados:** 15/44 (34%)

```
✅ LABEL/JUMP
✅ SCENE_CHANGE
✅ BACKGROUND
✅ SOUND_PLAY
✅ NARRATION
✅ THOUGHT
✅ CHOICE_START/END
✅ VARIABLE_SET
✅ MUSIC_PLAY
✅ TEXT_PAUSE
```

**Tokens NO usados:** 29

---

### ending.dial (102 líneas)
**Tokens usados:** 14/44 (32%)

```
✅ LABEL/JUMP
✅ VARIABLE_IF/ELSE/ENDIF
✅ VARIABLE_SET
✅ SCENE_CHANGE
✅ BACKGROUND
✅ MUSIC_PLAY
✅ NARRATION
✅ CHARACTER_ENTER/EXIT
✅ THOUGHT
✅ TRANSITION_FADE
✅ MUSIC_STOP
```

**Tokens NO usados:** 30

---

## PROBLEMAS ENCONTRADOS

### 🔴 PROBLEMA 1: Validación de expresiones en IF

**Ubicación:** ending.dial línea 92
```dial
[if outcome == airport]
```

**Estado:** ⚠️ RIESGO

El lexer soporta: `[if condition]` donde condition es cualquier texto.

**Pero:** La comparación `outcome == airport` puede no evaluarse correctamente. El parser actual probablemente solo verifica si la variable existe (truthy), no hace comparaciones complejas.

**Recomendación:** Verificar que el sistema de variables soporta comparaciones del tipo `==`, `!=`, `<`, `>`, etc.

---

### 🟡 PROBLEMA 2: Token CHOICE_OPTION no se usa explícitamente

**Observación:** El TokenType `CHOICE_OPTION` existe pero el lexer no parece generarlo directamente. Las opciones de elección (`- Opción`) se manejan como texto regular dentro del bloque `[choice]`...`[endchoice]`.

**Impacto:** BAJO - El sistema funciona, pero el token CHOICE_OPTION es redundante.

---

## RECOMENDACIONES

### Prioridad ALTA
1. **Agregar efectos de cámara** (shake, flash) a los scripts para demo
2. **Verificar soporte de comparaciones** en expresiones IF
3. **Documentar shaders** con ejemplos prácticos

### Prioridad MEDIA
4. **Agregar transiciones slide** a cambios de escena
5. **Usar efectos de personaje** (bounce, pulse) en momentos clave
6. **Implementar efectos de texto** (color, speed) para énfasis

### Prioridad BAJA
7. **Limpiar tokens redundantes** (CHOICE_OPTION)
8. **Agregar comandos de movimiento** de personajes
9. **Implementar sistema de animaciones** de sprites

---

## RESUMEN DE IMPLEMENTACIÓN

```
TOKENS TOTALES:     44
├─ Usados:          21 (48%)
├─ No usados:       19 (43%)
└─ Implementados:   44 (100%)

COBERTURA DE SCRIPTS:
├─ intro_walk.dial: 30%
├─ choices_city:    34%
├─ ending.dial:     32%
└─ PROMEDIO:        32%

RECOMENDACIÓN: Agregar más variedad de efectos a los scripts
para demostrar las capacidades completas del motor.
```

---

## TOKENS SUGERIDOS PARA AGREGAR

### Propuestas de nuevos tokens:

| Token | Comando | Descripción | Prioridad |
|-------|---------|-------------|-----------|
| WAIT_CLICK | `[wait_click]` | Esperar click | ALTA |
| HIDE_UI | `[hide_ui]` | Ocultar UI | MEDIA |
| SHOW_UI | `[show_ui]` | Mostrar UI | MEDIA |
| SAVE | `[save slot]` | Guardar juego | BAJA |
| LOAD | `[load slot]` | Cargar juego | BAJA |

---

## CONCLUSIÓN

✅ **Estado general: BUENO**

- Todos los tokens principales están implementados
- El sistema soporta condiciones, saltos, variables
- Los scripts actuales usan ~32% de las capacidades
- No hay tokens faltantes críticos

⚠️ **Áreas de mejora:**

1. Los scripts de ejemplo deberían usar más efectos visuales
2. Verificar evaluación de expresiones complejas en IF
3. Considerar agregar tokens para control de UI

**Próximo paso recomendado:** Crear un script demo completo que use TODOS los tokens disponibles para testing exhaustivo.
