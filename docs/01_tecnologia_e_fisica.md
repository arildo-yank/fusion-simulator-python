# FusionSim - Documentação Técnica e Física (v8.0)
**Autor:** Arildo Yank  
**Data:** Janeiro 2026

## 1. O Conceito do Tokamak
O FusionSim simula um reator de fusão nuclear do tipo **Tokamak**. O objetivo é confinar um plasma de isótopos de hidrogênio (Deutério e Trítio) usando campos magnéticos intensos para atingir temperaturas superiores a 150 Milhões de °C (15 keV), permitindo a fusão nuclear.

## 2. Modelagem do Plasma
O plasma não é tratado como um fluido único, mas sim através de uma abordagem híbrida partícula-fluido:

### 2.1. Geometria D-Shape
O confinamento segue a geometria "D-Shape" (usada no ITER e SPARC), definida parametricamente no código por:
- **R0 (Raio Maior):** O raio do toroide.
- **a (Raio Menor):** A espessura do tubo.
- **k (Elongação):** Estica o plasma verticalmente para melhorar a estabilidade.
- **d (Triangularidade):** Define a forma de "D", crucial para desviar turbulências.

### 2.2. Dinâmica de Partículas (`ConfinementParticle`)
Cada partícula visualizada representa um pacote de milhões de íons reais (macro-partículas).
- **Centro de Guia:** As partículas orbitam linhas de campo magnético ideais.
- **Fator q (Twist):** Simula a torção das linhas de campo. Partículas na borda giram em ângulos diferentes das do centro, criando cisalhamento magnético que estabiliza o plasma.
- **Agitação Térmica (Thermal Jitter):** Implementado na v8.0. Adiciona ruído estocástico à posição das partículas proporcional à raiz quadrada da temperatura ($\sqrt{T}$), simulando visualmente a pressão cinética e colisões.

## 3. Reação de Fusão e Nêutrons
A simulação calcula a taxa de reação baseada na densidade e temperatura atuais.

### 3.1. Critério de Lawson
O sistema monitora o produto triplo $n \cdot T \cdot \tau_E$ (Densidade x Temperatura x Tempo de Confinamento).
- Se o produto ultrapassa o limite físico, o reator entra em regime de **Breakeven** (Q > 1).

### 3.2. Nêutrons (`NeutronProjectile`)
Diferente dos íons (dourados) que ficam presos no campo magnético, os nêutrons gerados pela fusão:
1.  Não possuem carga elétrica.
2.  Ignoram a geometria toroidal.
3.  Viajam em trajetórias balísticas (retas) para fora do reator.
4.  São visualizados como traços ciano de alta velocidade.