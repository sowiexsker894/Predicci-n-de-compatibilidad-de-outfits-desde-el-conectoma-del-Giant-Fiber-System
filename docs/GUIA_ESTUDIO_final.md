# Guía de estudio para la defensa (pipeline, métricas y resultados)

Actualiza `agentes/05-que-estudiar.md` con la fase de afinado. Si una cifra no coincide con el informe, manda el informe `Informe_Final_Modelo_Fly_Grupo5_con_tuning.docx`.

## 1. La historia en 30 segundos

Se pregunta si la conectividad real del Giant Fiber System (327 neuronas) sirve como arquitectura para decidir si un outfit combina. Se comparó contra un MLP del mismo tamaño, la misma red con conexiones barajadas, XGBoost y Random Forest. **Respuesta: no aporta** (se acepta H0), ni con el entrenamiento original ni afinado. El mejor sistema es DeepFM + Random Forest (NDCG@5 = 0,767), y es el que usa la app.

## 2. El pipeline, en orden

1. **Datos.** 21 889 outfits de Polyvore → 15 012 vestibles. Atributos sacados del nombre y de la foto (color desde 30,3 % a 82,7 % de las prendas). El catálogo propio de 500 prendas solo llena clósets.
2. **Partición sin fuga.** Train 10 625, valid 2 194, test 2 193 outfits, sin productos compartidos. Valid y test tienen más vestidos (~37 % frente a 24 %).
3. **Negativos.** Dos falsos por cada real (aleatorio y difícil) → 45 036 outfits, un tercio reales. Train 31 875, valid 6 582, test 6 579.
4. **Etiquetas.** TTMn = real o falso. DLMn = reglas de armonía cumplidas (0 a 7). El 80,8 % de los reales saca 7/7.
5. **Vector.** Cada outfit son 464 conteos (8 lugares × atributos). Todos los modelos de la fase 2 ven lo mismo.
6. **Usuarios simulados.** 350 (300 mixtos, 50 de transferencia), 50 decisiones cada uno, partidas 35/7/8. El gusto es simulado; lo que la gente combina es real.
7. **Fase 1, DeepFM.** Aprende el gusto del usuario y se queda con el 25 % de candidatos.
8. **Fase 2.** Reordena ese 25 %: red GFS, MLP, barajada, pesos fijos, XGBoost o Random Forest.
9. **Puntaje final.** α · puesto(DeepFM) + (1 − α) · [β · puesto(real) + (1 − β) · puesto(armonía)]. α y β se eligen en validación.
10. **Evaluación.** NDCG@5 sobre 350 usuarios con 100 candidatos cada uno, 3 semillas, Wilcoxon por usuario, Holm.

## 3. Cómo entra el outfit a la mosca

464 conteos → una capa lineal → 311 neuronas de entrada (LC4 y LPLC2 juntas) → 4 pasos (3 tras el afinado) solo por conexiones reales de neuPrint → 2 TTMn (probabilidad de real) y 10 DLMn (armonía). Peso de cada conexión = signo × softplus(θ): la máscara y el signo no se pueden cambiar. Cuello de botella: todo pasa por 2 neuronas, DNp01.

## 4. Las métricas: qué mide cada una

| Métrica | Qué responde | Referencia |
|---|---|---|
| NDCG@5 | ¿Qué tan bien se ordenan los 100 candidatos de cada usuario? | Azar 0,492; techo 0,919 |
| AUC de TTMn | ¿Se separa un outfit real de uno falso, sin mirar al usuario? | 0,5 = azar |
| MAE de DLMn | Error sobre la armonía 0–7 | Predecir siempre 7 da 0,307 |
| Wilcoxon por usuario | ¿La diferencia entre dos sistemas es real? | p < 0,05; con Holm se corrige por comparar muchas veces |

No se mezclan: el NDCG lo domina el DeepFM (pesa 40–90 %), así que oculta que la GFS clasifica mal.

## 5. Resultados (test, media de 3 semillas)

**Ranking (NDCG@5, DeepFM + fase 2):** Random Forest 0,767 · XGBoost 0,758 · DeepFM solo 0,750 · GFS afinada 0,752 · GFS original 0,744 · MLP 0,744 (afinado 0,741) · barajada 0,748 (afinada 0,746).

**Fase 2 sola:**

| Modelo | AUC TTMn | MAE DLMn |
|---|---|---|
| MLP afinado | 0,647 | 0,248 |
| XGBoost | 0,640 | 0,180 |
| Random Forest | 0,623 | 0,190 |
| GFS afinada | 0,555 | 0,331 |
| GFS original | 0,549 | 0,341 |
| GFS barajada | 0,532 | 0,297 |

**Pruebas (p sin corregir):** GFS vs MLP 0,98 (original) / 0,17 (afinada); GFS vs barajada 0,48 / 0,29; DeepFM + GFS afinada vs DeepFM solo 0,91; Random Forest vs DeepFM solo 0,036 (0,29 con Holm).

## 6. Por qué salió así (lo que hay que poder decir)

- **La GFS clasifica peor** porque todo el outfit se comprime en 2 neuronas (DNp01) antes de TTMn. El MLP tiene capas anchas. Una red de escape está hecha para decidir "saltar o no", no para conservar combinaciones de prendas.
- **La red es casi toda excitadora** (0,27 % de las conexiones son inhibidoras, ninguna en el camino de entrada), así que el signo casi no restringe. Lo que restringe es la máscara.
- **La etiqueta de armonía varía poco** (80,8 % son 7/7), por eso el MAE de la GFS no le gana a predecir siempre 7.
- **Por qué empatan en NDCG:** el DeepFM aporta la mayor parte del orden y la fase 2 solo reordena.
- **El gusto es simulado.** El 80,3 % de "aceptación" (frente a 52,4 % al azar) lo calcula la misma simulación que creó las etiquetas, no son personas reales.

## 7. La fase de afinado (lo nuevo)

- **Qué se afinó (solo en validación, semilla 0):** pasos {3, 4, 6}, peso de la MSE {0,3; 1; 3}, weight decay {0; 1e-4; 1e-3}, lote {256, 512, 1024}. 27 combinaciones para la GFS y 27 para el MLP, mismo presupuesto.
- **Criterio fijado antes:** AUC de validación − MAE de validación / 7.
- **Qué eligió:** 3 pasos para la GFS (el único cambio real; es el mínimo con el que la señal llega a DLMn). Para el MLP: tasa 0,0003, peso MSE 3, weight decay 1e-3.
- **Qué quedó fijo:** máscara, signo, entrada, inicialización, tasa 0,001 de la GFS, activación.
- **Resultado:** mejora pequeña y no significativa (0,744 → 0,752). H0 se mantiene. Un resultado desfavorable tras un afinado justo es una respuesta válida.
- **Limitaciones:** una sola semilla en la búsqueda; no se probó otra forma de proyectar la entrada.

## 8. Preguntas que pueden hacer

1. ¿Por qué no editaron la máscara o el signo? Porque son la hipótesis; cambiarlos dejaría de probar la mosca.
2. ¿Por qué el MLP recibió el mismo presupuesto? Para que la comparación sea justa.
3. ¿Por qué no usan la GFS en la app? Porque ordena peor que Random Forest. La app muestra lo que mejor ordena; el informe muestra la hipótesis.
4. ¿Por qué 3 pasos? Porque la validación lo eligió y es el mínimo (la señal necesita 3 saltos hasta DLMn).
5. ¿Qué haría falta para otra conclusión? Otra forma de conectar el outfit al grafo (por ejemplo, columnas distintas para LC4 y LPLC2) y más semillas.
6. ¿Qué es lo real y qué lo simulado? Polyvore y las combinaciones son reales; usuarios, historial y gusto son simulados.

## 9. Dónde mirar

| Tema | Archivo |
|---|---|
| Red GFS y MLP | `src/modelo_fly/redes.py` |
| Afinado | `notebooks/hito3/07e_tuning_gfs_colab.ipynb`, `results/hito3/fase2_afinada/` |
| Ranking y α, β | `src/modelo_fly/ranking.py`, `notebooks/hito3/07d_ranking_final.ipynb` |
| Recomendador | `src/modelo_fly/recomendador.py` (`fase2="rf"` por defecto, `"gfs"` opcional) |
| Dataset | `agentes/04-dataset.md` |
| Cifras largas | `docs/HALLAZGOS_HITO3.md` |
