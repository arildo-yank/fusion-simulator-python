# FusionSim - Manual de Operação do Piloto
**Status:** Operacional

## 1. Procedimento de Startup (Partida a Frio)
O objetivo é criar o plasma sem causar uma disrupção imediata.

1.  **Configuração Magnética:**
    * Defina Campo Toroidal (Bt) > 5.0 T.
    * Defina Corrente de Plasma (Ip) ~ 5.0 MA.
    * *Checagem:* Garanta que o Fator de Segurança (q95) esteja acima de 3.0 (Verde).
2.  **Injeção de Gás:**
    * Aumente a densidade gradualmente até $1.0 \times 10^{19} m^{-3}$.
    * O plasma aparecerá tênue e escuro.

## 2. Rampa de Aquecimento (Heating)
Para elevar a temperatura de operação.

1.  **Ativar NBI (Neutral Beam Injection):**
    * Ligue os injetores de feixes neutros. Aumente a potência para 40-50 MW.
    * Observe a temperatura subir para a faixa de 3-5 keV.
2.  **Ativar ICRH (Opcional):**
    * Use aquecimento por Rádio Frequência para ajuste fino do centro.

## 3. Busca pela Ignição (Target: Q > 1.0)
Para sair do regime de consumo e entrar em produção de energia.

1.  **Compressão Magnética:**
    * Eleve o Campo Toroidal para **10.0 T - 12.0 T**.
    * Isso "endurece" o plasma e previne instabilidades.
2.  **Aumento de Corrente:**
    * Suba a Corrente de Plasma para **20.0 MA+**.
    * Isso melhora o tempo de confinamento ($\tau_E$).
3.  **Monitoramento Visual:**
    * O plasma deve brilhar intensamente (Branco/Dourado).
    * O efeito de "Jitter" (tremor) será visível.
    * **Nêutrons:** Você verá múltiplos traços azuis escapando do núcleo.
4.  **Confirmação:**
    * Verifique o painel de Telemetria: "Ganho de Energia (Q)" deve estar verde e > 1.00.

## 4. Procedimentos de Emergência
* **Disrupção (Flash Vermelho):** Se o plasma tocar a parede ou q95 < 2.0.
    * Ação: Corte imediato de combustível e redução suave da corrente (Soft Landing).
* **Beta Limit:** Se a pressão magnética não suportar a pressão do plasma.
    * Ação: Aumente o Campo Toroidal imediatamente.