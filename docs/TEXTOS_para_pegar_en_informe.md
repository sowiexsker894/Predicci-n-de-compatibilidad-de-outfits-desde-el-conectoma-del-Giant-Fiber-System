# Textos para pegar en el informe final (fase de afinado de la GFS)

Cinco inserciones, en el orden en que aparecen en el informe. Cada una dice dónde va. Las tablas están en formato markdown: en Word se pegan como texto y se convierten con *Insertar → Tabla → Convertir texto en tabla* (separador: `|`), o se rehacen a mano con el estilo de las demás tablas. Cifras: `results/hito3/fase2_afinada/`.

---

## 1. Resumen ejecutivo: un viñeta nueva en "Resultados principales"

Va justo después de la viñeta «La red con la conectividad de la mosca obtiene 0,744…».

> Se afinó el entrenamiento de la red sobre el mismo grafo (pasos de propagación, balance de pérdidas, weight decay y tamaño de lote, elegidos en validación y con el mismo presupuesto de búsqueda para el MLP de control). La red afinada obtiene 0,752: sigue sin distinguirse del MLP afinado (p = 0,17), de la red barajada (p = 0,29) ni del DeepFM solo (p = 0,91). La conclusión sobre H1 no cambia.

---

## 2. Sección nueva 5.7 (renumerar las siguientes) o "5.6 bis": Afinado de la red GFS

Va justo después de la conclusión de «5.6. Contraste de H1». Si prefieren no renumerar, titúlenla «5.6 bis».

**5.6 bis. Afinado de la red GFS sobre el grafo fijo**

El resultado de H1 valía solo para una forma de entrenar la red. Por eso se hizo una fase adicional que afina el entrenamiento sin tocar el grafo y repite la comparación.

**Qué quedó fijo.** La máscara de conexiones de neuPrint y el signo excitador/inhibidor de cada conexión (son la hipótesis), la entrada (una capa lineal de las 464 columnas a las 311 neuronas LC4 y LPLC2), la inicialización por conteo de sinapsis, la tasa de aprendizaje de 0,001, la activación y la parada temprana. No se afinó la proyección de entrada: una sola capa lineal equivale a dos capas separadas con la misma entrada, y repartir columnas distintas a LC4 y LPLC2 sería una decisión de diseño nueva, no un ajuste del entrenamiento.

**Qué se afinó y cómo.** Con la semilla 0 y solo con datos de validación se probaron 27 combinaciones de pasos de propagación {3, 4, 6}, peso de la MSE frente a la BCE {0,3; 1; 3} y weight decay {0; 1e-4; 1e-3}, y después el tamaño de lote {256, 512, 1024} sobre la mejor combinación. El criterio de elección se fijó antes de correr: AUC de TTMn menos MAE de DLMn dividido por 7, ambos en validación. Al MLP de control se le dio el mismo presupuesto (27 combinaciones de tasa de aprendizaje, peso de la MSE y weight decay, más el lote). La red barajada y la de pesos fijos usaron la configuración ganadora de la GFS, sin búsqueda propia. Nada se eligió mirando test.

**Qué eligió la validación.** Para la GFS, 3 pasos en lugar de 4; el peso de la MSE (1), el weight decay (1e-4) y el lote (512) se mantuvieron. Con 6 pasos el criterio cae de 0,545 a 0,484. Tres pasos es el mínimo con el que la señal llega a las DLMn (3 saltos), por lo que el óptimo queda en el borde de la grilla. Para el MLP: tasa de aprendizaje 0,0003, peso de la MSE 3, weight decay 1e-3 y lote 512.

Tabla 13. Fase 2 en test con el entrenamiento afinado (3 semillas; XGBoost y Random Forest, una semilla, sin cambios).

| Modelo | AUC TTMn | MAE DLMn | NDCG@5 con DeepFM |
|---|---|---|---|
| Red GFS afinada | 0,555 ± 0,046 | 0,331 | 0,752 |
| Red GFS original | 0,549 ± 0,039 | 0,341 | 0,744 |
| MLP afinado | 0,647 ± 0,002 | 0,248 | 0,741 |
| MLP original | 0,645 ± 0,002 | 0,294 | 0,744 |
| GFS barajada (configuración de la GFS) | 0,532 ± 0,023 | 0,297 | 0,746 |
| GFS con pesos fijos (configuración de la GFS) | 0,512 ± 0,009 | 0,392 | 0,748 |
| XGBoost | 0,640 | 0,180 | 0,758 |
| Random Forest | 0,623 | 0,190 | 0,767 |
| DeepFM solo | — | — | 0,750 |

Predecir siempre 7 da un MAE de 0,307.

Tabla 14. Comparaciones pareadas de NDCG@5 en test con la red afinada (350 usuarios; Wilcoxon pareado, IC 95 % por bootstrap). Con la corrección de Holm todos los p valen 1,00.

| Comparación | Diferencia | IC 95 % | p |
|---|---|---|---|
| GFS afinada vs MLP afinado | +0,011 | [−0,003; 0,026] | 0,17 |
| GFS afinada vs GFS barajada afinada | +0,006 | [−0,003; 0,014] | 0,29 |
| DeepFM + GFS afinada vs DeepFM solo | +0,001 | [−0,007; 0,011] | 0,91 |
| GFS afinada vs GFS original | +0,008 | [−0,001; 0,016] | 0,13 |
| GFS afinada vs Random Forest | −0,015 | [−0,030; 0,000] | 0,11 |

**Lectura de H1.** Se mantiene H0. Al afinar, la red sube un poco (NDCG@5 de 0,744 a 0,752; AUC de 0,549 a 0,555), pero la mejora cae dentro de la variación entre semillas y no es significativa. En NDCG@5 la red afinada queda por encima del MLP y de la barajada, con diferencias de 0,006 a 0,011 cuyos intervalos incluyen el cero; parte de esa ventaja viene de que el MLP afinado empeoró en ranking (0,741) aunque mejoró en AUC y en MAE. En la tarea propia de la fase 2 la brecha sigue: AUC 0,555 contra 0,647 del MLP, y el MAE de la armonía (0,331) no supera al de predecir siempre 7 (0,307). La red barajada tiene un MAE mejor (0,297) que la red con el mapa real. DeepFM + GFS afinada no se distingue del DeepFM solo y Random Forest sigue siendo el sistema que mejor ordena.

**Conclusión de la fase.** Afinar pasos de propagación, balance de pérdidas, weight decay y lote no cambió la respuesta: con esta forma de conectar el outfit al grafo, la conectividad específica del Giant Fiber System no aporta frente a los controles. La explicación mecánica sigue siendo el cuello de botella de las 2 neuronas DNp01 antes de TTMn. Quedan sin explorar la forma de proyectar la entrada (que sería un cambio de diseño) y una búsqueda con más semillas, porque esta usó una sola y la elección tiene ruido. Los pesos de la red afinada están en `models/` y `recomendar()` puede usarlos con `fase2="gfs"`; el sistema desplegado sigue siendo DeepFM + Random Forest porque es el que mejor ordena.

---

## 3. Sección 5.6, párrafo «Conclusión»: frase final a agregar

Al final del párrafo que termina «…Random Forest suma +0,017 (p = 0,036 sin corregir).»:

> Esta conclusión se repitió con la red afinada (sección 5.6 bis) y no cambió.

---

## 4. VI. Conclusiones y siguientes pasos: reemplazar el primer párrafo sobre la GFS

Sustituye «La red con la conectividad del Giant Fiber System es tan buena como un MLP de su tamaño, pero no mejor que la misma red con las conexiones barajadas. La conectividad específica de la mosca no aporta en esta tarea: se acepta H0.» por:

> La red con la conectividad del Giant Fiber System ordena igual que un MLP de su tamaño, pero no mejor que la misma red con las conexiones barajadas. Al clasificar outfits reales contra falsos queda por debajo del MLP y de los árboles. Se repitió la comparación afinando el entrenamiento sobre el grafo fijo (pasos de propagación, balance de pérdidas, weight decay y lote, elegidos en validación y con el mismo presupuesto para el MLP) y el resultado no cambió: la conectividad específica de la mosca no aporta en esta tarea y se acepta H0. Un resultado desfavorable después de un afinado justo es también una respuesta a la pregunta de investigación.

---

## 5. Limitaciones: reemplazar la limitación 6

Sustituye «El resultado sobre H1 vale para esta forma de conectar el outfit al conectoma (capa lineal a las 311 neuronas de entrada, 4 pasos de propagación).» por:

> El resultado sobre H1 vale para esta forma de conectar el outfit al conectoma (capa lineal a las 311 neuronas de entrada). Se afinaron los pasos de propagación, el balance de pérdidas, el weight decay y el lote en validación, con el mismo presupuesto para el MLP de control, y la conclusión no cambió. No se probó otra forma de proyectar la entrada y la búsqueda usó una sola semilla.
