# Propuesta de sección para el informe: afinado de la red GFS (fase adicional)

Texto propuesto, para pegar tras la sección 5.6 (Contraste de H1) y para actualizar la limitación 6. No reemplaza nada del informe. Fuente: `notebooks/hito3/07e_tuning_gfs_colab.ipynb`, resultados en `results/hito3/fase2_afinada/`.

## 5.6 bis. Afinado de la red GFS sobre el grafo fijo

**Motivo.** El resultado de H1 valía solo para una forma de entrenar la red (limitación 6). Se hizo una fase adicional que afina el entrenamiento, sin tocar el grafo, y se repite la comparación.

**Qué quedó fijo (es la hipótesis).** La máscara de conexiones de neuPrint, el signo excitador/inhibidor de cada conexión, la entrada (una capa lineal de las 464 columnas a las 311 neuronas LC4 y LPLC2), la inicialización por conteo de sinapsis, la tasa de aprendizaje 0,001, la activación y la parada temprana. No se afinó la proyección de entrada: una sola capa lineal equivale a dos capas separadas con la misma entrada, y repartir columnas distintas a LC4 y LPLC2 sería una decisión de diseño nueva, no una perilla.

**Qué se afinó.** Con la semilla 0 y solo en validación, 27 combinaciones de pasos de propagación {3, 4, 6}, peso de la MSE frente a la BCE {0,3; 1; 3} y weight decay {0; 1e-4; 1e-3}, más una segunda ronda con tamaño de lote {256, 512, 1024}. El criterio se fijó antes de correr: AUC de validación de TTMn menos MAE de validación de DLMn dividido por 7. Al MLP de control se le dio el mismo presupuesto (27 combinaciones: tasa de aprendizaje, peso de la MSE y weight decay, más el lote). La GFS barajada y la GFS con pesos fijos usaron la configuración ganadora de la GFS, sin búsqueda propia.

**Qué eligió la validación.**
- GFS: 3 pasos (antes 4); peso de la MSE 1, weight decay 1e-4 y lote 512 se mantuvieron. El único cambio real es un paso menos. El criterio de validación subió de 0,527 (configuración original) a 0,545. Con 6 pasos baja a 0,484. Tres pasos es el mínimo con el que la señal llega a DLMn (3 saltos), así que el óptimo queda en el borde de la grilla y no hay forma de explorar más allá sin cortar el camino biológico.
- MLP: tasa 0,0003, peso de la MSE 3, weight decay 1e-3, lote 512. El criterio subió de 0,609 a 0,615 en su búsqueda.

**Resultados en test** (media de 3 semillas; XGBoost y Random Forest, semilla única, sin cambios).

| Modelo | AUC TTMn | MAE DLMn | NDCG@5 (DeepFM + modelo) |
|---|---|---|---|
| GFS afinada | 0,555 ± 0,046 | 0,331 | 0,752 |
| GFS original (07b) | 0,549 ± 0,039 | 0,341 | 0,744 |
| MLP afinado | 0,647 ± 0,002 | 0,248 | 0,741 |
| MLP original (07b) | 0,645 ± 0,002 | 0,294 | 0,744 |
| GFS barajada (config. GFS) | 0,532 ± 0,023 | 0,297 | 0,746 |
| GFS pesos fijos (config. GFS) | 0,512 ± 0,009 | 0,392 | 0,748 |
| XGBoost | 0,640 | 0,180 | 0,758 |
| Random Forest | 0,623 | 0,190 | 0,767 |
| DeepFM solo | | | 0,750 |

Predecir siempre 7 da un MAE de 0,307: la GFS afinada (0,331) sigue sin superarlo.

**Contrastes por usuario** (NDCG@5, 350 usuarios, Wilcoxon; ningún p corregido por Holm baja de 1,0):

| Comparación | Diferencia | IC 95 % | p (sin corregir) |
|---|---|---|---|
| GFS afinada vs MLP afinado | +0,011 | [−0,003; +0,026] | 0,17 |
| GFS afinada vs barajada afinada | +0,006 | [−0,003; +0,014] | 0,29 |
| DeepFM + GFS afinada vs DeepFM solo | +0,001 | [−0,007; +0,011] | 0,91 |
| GFS afinada vs GFS original | +0,008 | [−0,001; +0,016] | 0,13 |
| GFS afinada vs Random Forest | −0,015 | [−0,030; −0,000] | 0,11 |

**Lectura de H1 actualizada.** Se mantiene H0. Tras afinar, la GFS sube levemente (NDCG@5 de 0,744 a 0,752; AUC de 0,549 a 0,555), pero la mejora cae dentro de la variación entre semillas y no es significativa. En NDCG@5 el signo ahora favorece a la GFS frente al MLP y la barajada, pero con diferencias de 0,006 a 0,011 cuyos intervalos incluyen el cero. La ventaja frente al MLP viene en buena parte de que el MLP afinado empeoró en ranking (0,741), aunque mejoró en AUC y en MAE. En la tarea propia de la fase 2 la brecha persiste: la GFS afinada queda en AUC 0,555 contra 0,647 del MLP, y su MAE de armonía no le gana a predecir siempre 7. La GFS barajada tiene un MAE mejor (0,297) que la GFS con el mapa real (0,331). DeepFM + GFS afinada no se distingue del DeepFM solo (p = 0,91), y Random Forest sigue siendo el mejor sistema por ranking.

**Conclusión.** El afinado de pasos de propagación, balance de pérdidas, weight decay y lote no cambia la respuesta: la conectividad específica del Giant Fiber System no aporta frente a los controles en este problema, con esta forma de conectar el outfit al grafo. La explicación mecánica sigue siendo el cuello de botella de las 2 neuronas DNp01 antes de TTMn. Queda sin explorar la forma de proyectar la entrada (asignar columnas distintas a LC4 y LPLC2), que sería un cambio de diseño y no un afinado, y un afinado con más semillas (la búsqueda usó una sola, así que la elección tiene ruido).

**Limitación 6 (texto sugerido).** «El resultado vale para esta forma de conectar el outfit al grafo (capa lineal a las 311 neuronas de entrada). Se afinaron pasos de propagación, balance de pérdidas, weight decay y lote en validación, con el mismo presupuesto para el MLP de control, y la conclusión no cambió. No se probó otra forma de proyectar la entrada, y la búsqueda usó una sola semilla.»

## Integración en `recomendar()`

`recomendar(..., fase2="rf")` es el valor por defecto y no cambió. Con `fase2="gfs"` y `gfs=cargar_gfs(root)` usa la GFS afinada (semilla 0, la de menor pérdida de validación; α = 0,8 y β = 0,5 elegidos en validación). Los pesos están en `models/gfs_afinada_pesos.npz` (inferencia solo con numpy) y `models/gfs_afinada_pesos.pt` (PyTorch), con `models/gfs_afinada_meta.json`. La app sigue usando DeepFM + Random Forest, porque es el que mejor ordena.
