# FusionSim - Física Nuclear Avançada & Mecânica Quântica
**Autor:** Arildo Yank
**Data:** Janeiro 2026
**Descrição:** Detalhamento dos fenômenos subatômicos que governam a reação de fusão D-T.

## 1. O Campo de Batalha: Repulsão Eletrostática
Para que a fusão ocorra, dois núcleos atômicos devem se tocar. No entanto, ambos possuem carga positiva.
* **Barreira de Coulomb:** A força eletrostática cria um campo de repulsão que cresce exponencialmente à medida que os núcleos se aproximam.
* **Física Clássica vs. Realidade:** Pela mecânica newtoniana clássica, a temperatura necessária para vencer essa barreira "na força bruta" seria de bilhões de graus. O Sol (15 milhões °C) não teria energia suficiente para fundir hidrogênio.

> **No FusionSim:** Este fenômeno é representado pela necessidade de atingir temperaturas de ~10-15 keV. Abaixo disso, a energia cinética (velocidade) das partículas é insuficiente para superar a probabilidade de repulsão.

## 2. O "Cheat Code": Tunelamento Quântico
A fusão só é possível nas temperaturas operacionais de um Tokamak (150 milhões °C) devido à natureza probabilística da matéria.

### 2.1. Dualidade Onda-Partícula
No nível quântico, os íons de Deutério e Trítio não são esferas sólidas, mas **ondas de probabilidade**. A posição da partícula não é um ponto fixo, mas uma distribuição estatística.

### 2.2. Atravessando a Barreira
Quando a "onda" de um íon colide com a Barreira de Coulomb:
1.  A maior parte da onda é refletida (o íon é repelido).
2.  Uma pequena fração da onda **atravessa a barreira**.
3.  Isso permite que o núcleo *apareça* do outro lado da barreira de repulsão, mesmo sem ter energia cinética suficiente para escalá-la.

**Janela de Gamow:** É a faixa de temperatura onde a velocidade das partículas maximiza essa probabilidade de tunelamento. No simulador, isso ocorre perto de 15 keV.

## 3. A Fusão: Força Nuclear Forte
Uma vez que o tunelamento permite que os núcleos se aproximem a uma distância de $10^{-15}$ metros (1 femtômetro):
* A **Força Nuclear Forte** entra em ação.
* Ela é ~100x mais intensa que a força eletromagnética, mas tem alcance curtíssimo.
* Ela atua como um "velcro subatômico", fundindo os núcleos instantaneamente em um novo elemento.

## 4. O Pagamento Energético ($E=mc^2$)
A reação Deutério ($^2H$) + Trítio ($^3H$) resulta em Hélio ($^4He$) + Nêutron ($n$).

### 4.1. Defeito de Massa
A soma da massa dos ingredientes (D + T) é maior que a soma do produto (He + n).
* A massa "perdida" é convertida em energia cinética pura.

### 4.2. Distribuição de Energia (17.6 MeV Total)
A energia liberada não é dividida igualmente. Pela conservação de momento:
1.  **Nêutron (14.1 MeV):** Por ser mais leve, é ejetado a ~52.000 km/s (17% da velocidade da luz).
    * *No FusionSim:* Visualizados como projéteis azuis (`NeutronProjectile`) que ignoram o campo magnético.
2.  **Hélio / Partícula Alfa (3.5 MeV):** É pesado e carregado positivamente.
    * *No FusionSim:* Permanece preso no campo magnético, transferindo seu calor para o resto do plasma (Auto-aquecimento).

## 5. Resumo da Abstração no Código
| Fenômeno Real | Representação no Código (v8.0) |
| :--- | :--- |
| **Temperatura / Pressão Cinética** | `Thermal Jitter` (Tremor das linhas) |
| **Probabilidade de Tunelamento** | Algoritmo de `spawn_chance` baseado em keV |
| **Nêutrons de Alta Energia** | Classe `NeutronProjectile` (Balística) |
| **Aquecimento Alfa** | (Planejado para v9.0) Contribuição para o `temp_kev` |