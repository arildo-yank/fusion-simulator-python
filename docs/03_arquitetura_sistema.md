# FusionSim - Arquitetura de Software
**Stack:** Python 3.11, PyQt6, PyOpenGL, NumPy

## 1. Estrutura de Classes (`ui/view_3d_advanced.py`)

### `ConfinementParticle` (Dataclass)
A unidade fundamental da simulação visual.
- Armazena coordenadas toroidais ($\rho, \theta, \phi$).
- Mantém um `deque` (fila) de posições passadas para desenhar o rastro (trail).
- **Método `update`:** Calcula a nova posição baseada na física do Tokamak e aplica o deslocamento aleatório (Jitter) baseado na temperatura global.

### `NeutronProjectile`
Classe para simulação de partículas não-confinadas.
- Gera vetores de velocidade aleatórios na criação.
- Não obedece às equações de campo magnético.
- Possui ciclo de vida (`life`) curto para efeito de fade-out visual.

### `TokamakGLWidget` (QOpenGLWidget)
O motor de renderização principal.
- **Pipeline Gráfico:** Utiliza OpenGL de modo imediato (Legacy) otimizado com `GL_LINE_SMOOTH` e `GL_BLEND`.
- **Additive Blending:** O método `draw_plasma` usa `glBlendFunc(GL_SRC_ALPHA, GL_ONE)` para que linhas sobrepostas somem suas cores, criando o efeito de núcleo branco incandescente.

## 2. Loop de Simulação (`game_loop`)
Executado a cada 16ms (~60 FPS) via `QTimer`.

1.  **Física:** Atualiza a posição de todas as 2000+ partículas baseadas no `dt` (delta time).
2.  **Lógica de Reação:** Verifica se `temp_kev > 2.0`. Se sim, calcula probabilidade estocástica de gerar novos `NeutronProjectile`.
3.  **Renderização:** Limpa o buffer e redesenha:
    * Bobinas (Fundo)
    * Vaso de Contenção (Vidro transparente)
    * Plasma (Aditivo)
    * Nêutrons (Linhas)
    * HUD (QPainter 2D Overlay)

## 3. Integração com Interface
O widget 3D expõe métodos (`set_plasma_state`) que são chamados pelo controlador principal (PID Controller) da aplicação, garantindo que o visual reaja em tempo real aos sliders do painel de controle.