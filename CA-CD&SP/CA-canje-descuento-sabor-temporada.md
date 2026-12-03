# Criterios de Aceptación — Canje de descuento por sabor de temporada (Pinkberry)

**Fuente:** Figma `PB | Banner Temporada`, nodo `2042:7576` (happy path + 2 estados de checkout: vacío y error).
**Formato:** descriptivo (cada criterio es una condición verificable redactada en prosa, sin Gherkin).
**Revisiones incorporadas:** Desarrollo (viabilidad técnica) y QA (cobertura y casos borde).
**Estado:** borrador para validación del PO. Los puntos marcados **[DECISIÓN PENDIENTE]** no se pueden cerrar solo con el diseño.

---

## 1. Resumen y reglas de negocio

**Historia.** Como cliente de Pinkberry, quiero copiar un código promocional desde la página de producto y pegarlo en el checkout para obtener el 40% de descuento en el cup de sabor Chocolate, el sabor de la semana.

**Reglas dadas (inamovibles):**

- **R1.** El código se copia en la PDP y se pega en el checkout.
- **R2.** El usuario no ve el descuento reflejado hasta el checkout.
- **R3.** El descuento se aplica a un ítem específico, no al pedido completo.
- **R4.** Si el código está vencido o pertenece a otro canal, se muestra un mensaje de error.

**Recorrido (9 pantallas):** PDP con banner → modal "¡40% OFF en Chocolate!" → toast "Código copiado" → selección de cup y toppings con tag en la opción Chocolate → carrito (sin descuento) → checkout paso 3, campo vacío → código aplicado → pago con tarjeta (Niubiz) → confirmación.

---

## 2. Criterios de aceptación

### CA-01 · Banner promocional en la PDP

1. La PDP del producto elegible muestra un banner verde con el texto "40% OFF con [CÓDIGO]" y la instrucción "Elige el sabor Chocolate en tu cup".
2. El banner es interactivo: al tocarlo abre el modal informativo. Debe poder activarse con teclado y lector de pantalla (es un botón, no un contenedor genérico).
3. El banner solo aparece mientras la promoción está vigente y en el canal habilitado. Fuera de vigencia o canal, no se muestra.
4. El precio del producto en la PDP no cambia por la promoción. El banner no muestra monto rebajado, en cumplimiento de R2.

### CA-02 · Modal informativo del código

1. El modal muestra el título "¡40% OFF en Chocolate!", los tres pasos (elige un cup sabor Chocolate, ingresa el código en el checkout, recibe el descuento), el código en texto visible, el botón "Copiar código" y el legal con enlace "Ver más términos y condiciones".
2. El modal se cierra con la X, con el gesto de volver y con Escape. Al cerrarse, el foco regresa al banner. Mientras está abierto, el foco no sale del modal.
3. El código mostrado en el modal es **idéntico** al del banner, al del tag de la opción y al que el checkout acepta. **[DECISIÓN PENDIENTE — ver H-01]**.
4. El paso 2 debe nombrar el lugar real donde se ingresa el código ("Cupones", en el paso de Pago), para que el usuario no lo busque en el carrito.
5. El enlace de términos y condiciones abre el contenido completo y permite volver al modal sin perder el estado. **[DECISIÓN PENDIENTE: destino]**.
6. El legal debe indicar vigencia, tamaños elegibles y qué significa "sujeto a ingredientes seleccionados". Hoy es ambiguo.

### CA-03 · Copiado del código

1. Al tocar "Copiar código", el valor visible queda en el portapapeles y aparece el toast "Código copiado".
2. El toast solo se muestra si la copia realmente funcionó. Si el navegador deniega el permiso o no soporta la API, no se muestra "Código copiado": se ofrece un respaldo (código seleccionable para copia manual) y un mensaje claro.
3. El toast aparece una sola vez por acción aunque el usuario toque varias veces, se oculta solo, no tapa el botón principal y se anuncia por lector de pantalla.
4. Tras copiar, el modal puede avanzar al mensaje "Agrega los toppings que prefieras", pero el usuario conserva una forma de volver a ver y copiar el código. El tag de la opción Chocolate no es copiable y no sirve como respaldo.
5. El texto copiado no contiene espacios ni caracteres invisibles.

### CA-04 · Indicador del sabor elegible en la PDP

1. En el grupo "Elige el sabor de tu Cup", la opción Chocolate muestra el tag "40% OFF – [CÓDIGO]". La opción Original no muestra tag.
2. El tag es informativo: no modifica el precio del botón "Agregar (S/…)" ni el precio de la opción (R2).
3. El tag no debe leerse como un precio ya rebajado. El texto lo valida legal. **[DECISIÓN PENDIENTE]**.
4. El tag cumple contraste AA y no depende solo del color. Se evalúa que el rojo no transmita "error" en una promoción.
5. Los grupos requeridos (sabor y 3 toppings) siguen bloqueando el botón "Agregar" hasta completarse. Elegir o no Chocolate no altera esa validación.

### CA-05 · Carrito

1. Con el cup agregado, el resumen del carrito muestra Subtotal, Delivery y Total, **sin línea de descuento**, aunque el código haya sido copiado (R2).
2. El código no se aplica automáticamente en el carrito, ni se pega solo.
3. Si el usuario vuelve del checkout con un cupón ya aplicado, el carrito no puede mostrar totales distintos a los del checkout. **[DECISIÓN PENDIENTE: ver o no la línea de descuento en ese caso; contradice R2 si se muestra]**.

### CA-06 · Checkout: campo de cupón (estado inicial)

1. El paso 3 (Pago) muestra la sección "Cupones" con el campo "Cupón de descuento" y la acción de aplicar.
2. El campo acepta pegado y escritura manual con el mismo resultado.
3. Antes de enviar, el código se normaliza: se eliminan espacios al inicio y final, saltos de línea y caracteres invisibles, y se compara sin distinguir mayúsculas de minúsculas.
4. Con el campo vacío, la acción de aplicar está deshabilitada o muestra validación; no se envía una solicitud vacía.
5. El detalle de compra muestra Descuentos en S/ 0.00 hasta que un cupón válido se aplique. Este es el primer punto de la compra donde el usuario puede ver el descuento (R2).
6. La acción se nombra igual en todos los estados ("Agregar" en vacío y "Aplicar" en error es una inconsistencia del diseño). **[DECISIÓN PENDIENTE: un solo término]**.
7. Un doble toque sobre la acción genera una sola solicitud y un solo descuento.

### CA-07 · Aplicación exitosa del cupón

1. Si el código es válido, vigente, del canal correcto y el carrito contiene un ítem elegible, el campo se reemplaza por un chip con el código y una X para quitarlo, y aparece el banner verde de confirmación.
2. El mensaje de éxito debe estar bien redactado ("Cupón aplicado correctamente") y, idealmente, indicar el ahorro.
3. **El éxito implica descuento mayor a cero.** La línea Descuentos muestra el monto real (negativo) y el Total se recalcula. El diseño actual muestra "- S/ 0.00" y Total 88.20 tras el éxito. Se trata como error de mock y no como comportamiento esperado.
4. Si el código es válido pero el carrito no tiene un ítem elegible, **no** se muestra éxito: se muestra el error de "no aplicable" (CA-08.5).
5. El descuento se aplica **únicamente** al ítem elegible (R3). Delivery, otros productos y otros cups no cambian. El descuento nunca supera el monto elegible y el Total nunca es negativo.
6. Los montos se redondean a 2 decimales con una regla única; Subtotal − Descuentos + Delivery = Total siempre. **[DECISIÓN PENDIENTE: regla de redondeo y si el cálculo es con o sin IGV]**.
7. El resultado es el mismo con cualquier método de pago elegido (tarjeta, Yape, POS, efectivo), salvo que negocio defina restricciones. **[DECISIÓN PENDIENTE]**.

### CA-08 · Errores de validación

Cada causa tiene un mensaje propio, claro y en lenguaje del usuario. El campo pasa a estado de error (borde y texto rojos, mensaje debajo), conserva el texto escrito y se puede corregir sin volver a empezar. El mensaje se anuncia por lector de pantalla como alerta. Al editar el campo, el error se limpia.

| # | Causa | Comportamiento esperado |
|---|---|---|
| 1 | Código vencido (R4) | Mensaje específico de "vencido". No se aplica descuento. |
| 2 | Código de otro canal (R4) | Mensaje específico de "no válido para este canal". No se aplica descuento. |
| 3 | Código inexistente | Mensaje de "código no válido". |
| 4 | Código ya usado o con límite alcanzado | Mensaje específico. |
| 5 | Código válido pero sin ítem elegible | Mensaje que indica qué elegir. El diseño actual muestra "Elige un cup sabor 'Chocolate' para aplicar este cupón." y cubre únicamente este caso. |
| 6 | Falla de red, tiempo agotado o error del servidor | Error recuperable que permite reintentar; nunca aparece un chip de éxito falso. |

**Notas:**

- El diseño actual usa un solo mensaje y lo muestra con "DELIVERYFREE", un código que no corresponde a sabor. El mensaje debe corresponder a la causa real del código ingresado.
- **[DECISIÓN PENDIENTE]** Si, por seguridad, se oculta que un código existe pero es de otro canal, el caso 2 se fusiona con el 3. Seguridad y negocio deciden.
- Falta diseño para los casos 1, 2, 3, 4 y 6.

### CA-09 · Quitar o reemplazar el cupón

1. Al tocar la X del chip, el cupón se retira, el campo vuelve al estado inicial y el Total vuelve al valor sin descuento.
2. Se puede volver a aplicar el mismo código tras quitarlo.
3. Solo puede haber un cupón activo por pedido. Si se intenta aplicar un segundo, el sistema lo rechaza o lo reemplaza con aviso explícito. **[DECISIÓN PENDIENTE]**.
4. Reaplicar el mismo código nunca genera un doble descuento.

### CA-10 · Cambios en el pedido después de aplicar el cupón

1. Si el usuario cambia cantidad, sabor o tamaño, o elimina el ítem elegible, los montos se recalculan.
2. Si el ítem deja de ser elegible, el cupón se retira o se marca como no aplicable, **con aviso visible**. Nunca se mantiene el descuento sin ítem elegible.
3. Con cantidad mayor a 1, o con dos cups Chocolate, el descuento se aplica según la regla definida. **[DECISIÓN PENDIENTE: una unidad, todas o con tope; base de cálculo: solo cup o cup más toppings]**.
4. Con un carrito mixto (Chocolate y otros sabores), el descuento recae solo en las líneas elegibles.
5. Un cambio de dirección o tipo de entrega que modifique el delivery no altera el monto del descuento.

### CA-11 · Persistencia y vigencia

1. El cupón aplicado se conserva al recargar el checkout, volver al carrito y regresar, o reintentar un pago fallido. El estado es consistente (se mantiene o se limpia, pero siempre igual y con totales correctos).
2. El cupón se **revalida al momento de pagar**. Si venció entre aplicarlo y pagar, el usuario ve un aviso, el Total se actualiza sin descuento y no se cobra el descuento.
3. La vigencia usa el reloj del servidor y una zona horaria única. **[DECISIÓN PENDIENTE: zona (America/Lima propuesta), hora de corte e inclusividad]**.
4. Una sesión expirada o el paso de invitado a usuario registrado no deja un cupón en estado inconsistente.

### CA-12 · Pago y confirmación

1. Con el cupón aplicado, el cobro por el método elegido es por el Total con descuento.
2. Si el pago falla o el usuario cierra el modal de pago, el cupón no se consume y el Total es el mismo al reintentar. El uso del cupón se consume al confirmar la orden, no al aplicarlo.
3. La confirmación muestra Subtotal, Descuentos (monto real), Costo de envío y Total, coherentes con lo que el usuario vio en el checkout. El diseño actual muestra "Descuentos S/ 0.00", lo que contradice el objetivo del flujo; se toma como error de mock.
4. El descuento mostrado en la confirmación es el guardado en la orden, no un recálculo. El mismo valor aparece en el historial de pedidos, el correo y el comprobante.
5. El formato del descuento es consistente entre checkout y confirmación (signo y moneda).
6. El modal de pago con tarjeta solo se abre con los datos válidos del paso previo; el cupón no altera los campos de tarjeta.

### CA-13 · Accesibilidad, copy y analítica

1. Todos los elementos nuevos (banner, modal, tag, toast, campo, error, chip y su X) tienen nombre accesible, foco visible, objetivos táctiles de al menos 44 px y contraste AA. Nada depende solo del color.
2. El flujo funciona sin cortes a 320 px de ancho, con zoom y con texto grande.
3. El copy del flujo se unifica en un glosario: un código, un término de acción, "Cupón aplicado" (gramática), tamaño con un solo nombre ("mediano" vs "Large").
4. Se registran eventos: clic en banner, vista del modal, copiado (éxito o falla), intento de aplicar (con resultado y causa), cupón aplicado (monto), cupón retirado, y cupón/descuento en inicio de checkout y compra. Sin datos personales.
5. El endpoint de validación tiene límite de intentos para impedir adivinar códigos por fuerza bruta.

---

## 3. Mapa de lo no evidente (hallazgos del diseño)

| ID | Prioridad | Hallazgo | Impacto |
|---|---|---|---|
| H-01 | Alta | **Tres códigos distintos:** PINKB123 (banner y tag), PINKBERRY123 (modal), SABORDELMESPB (chip aplicado). | El usuario copia un código que el sistema podría rechazar. Se rompe el happy path. |
| H-02 | Alta | **Éxito sin descuento:** tras "Cupón aplicada correctamente" el descuento sigue en 0.00 y el Total no cambia. | Falso positivo; QA y desarrollo podrían tomarlo como criterio. |
| H-03 | Alta | **Confirmación con Descuentos S/ 0.00.** | Riesgo de cobrar sin descuento y de reclamos. |
| H-04 | Alta | **Un solo mensaje de error** para todas las causas, y mostrado con un código que no es de sabor. | No cumple R4: faltan vencido y otro canal. |
| H-05 | Alta | **Regla del descuento por ítem sin definir** (qué unidades, qué base, qué tamaños, tope). | No se puede calcular el monto ni probar. |
| H-06 | Alta | **Chocolate es una opción del producto, no un SKU.** El motor de promociones debe evaluar las opciones de la línea del carrito. | Riesgo técnico: si el carrito no guarda esa opción, el cupón nunca valida. |
| H-07 | Media | **Falta definir el estado "cupón válido pero ya no aplica"** al editar el carrito. | Descuento fantasma o error sin explicación. |
| H-08 | Media | **Expiración:** zona horaria, hora de corte y revalidación al pagar. | Reclamos de borde (cupón válido "a las 23:59"). |
| H-09 | Media | **Canal:** cómo se identifica (web, app, POS, delivery) y si "delivery" es canal o tipo de entrega. | Mensaje de otro canal mal disparado. |
| H-10 | Media | **Solo se muestra pago con tarjeta.** Faltan Yape, POS y efectivo frente al cupón. | Cobertura incompleta. |
| H-11 | Media | **El modal pierde acceso al código** tras copiar. | El usuario no puede recopiar si lo necesita. |
| H-12 | Media | **El paso 2 del modal dice "en el checkout"**; el campo está en la sección Cupones del paso Pago. | Fricción y búsqueda del campo. |
| H-13 | Baja | **Copy inconsistente:** "Agregar" vs "Aplicar"; "Cupón aplicada"; "mediano" vs "Large" vs "medianos y grandes". | Percepción de baja calidad y dudas de elegibilidad. |
| H-14 | Baja | **Tag rojo para una promoción** (semántica de error) y contraste por validar. | Confusión visual. |
| H-15 | Baja | **Vigencia y destino de T&C no definidos**; legal ambiguo. | Reclamos legales. |

---

## 4. Decisiones pendientes para el PO

1. ¿Cuál es el código canónico? ¿Es genérico para todos o único por usuario? ¿Distingue mayúsculas?
2. ¿El 40% aplica a una unidad o a todas las del sabor? ¿Sobre el cup o sobre el cup con toppings? ¿Hay tope en soles?
3. ¿Qué tamaños son elegibles? El legal dice mediano y grande; la PDP dice "mediano"; el carrito dice "Large". ¿Hay mínimo de compra?
4. Cupón válido sin ítem elegible: ¿error (recomendado) o éxito con descuento S/ 0?
5. Si se cambia o elimina el ítem elegible: ¿se retira con aviso o queda inactivo?
6. ¿Límite de usos por cliente, por pedido y global? ¿Cuándo se consume (aplicar, pagar, entrega)?
7. Vigencia: fecha, hora de corte y zona horaria exactas.
8. Canales admitidos y cómo se identifican. ¿POS tiene su propio canje?
9. ¿Combinable con otros cupones, promociones automáticas o DELIVERYFREE?
10. Textos finales de error por causa; ¿se oculta la causa por seguridad?
11. ¿El carrito muestra la línea de descuento si el cupón ya está aplicado?
12. ¿Se prellena el código al llegar al checkout, o el pegado sigue siendo manual? (R1 indica pegado manual).
13. ¿Cómo se prorratea el descuento en reembolsos o cancelaciones?

---

## 5. Matriz de cobertura (para QA)

Cada escenario referencia el criterio que lo valida. La cobertura es total cuando todos los escenarios tienen casos de prueba ejecutados.

| Escenario | CA |
|---|---|
| P01 Happy path completo, de PDP a confirmación con descuento 40% | 01–12 |
| P02 Montos idénticos entre checkout y confirmación | 12 |
| P03 Pegar y escribir a mano dan el mismo resultado | 06 |
| P04 Mediano y grande aplican | 07 |
| P05 Quitar con X restituye el Total y permite reaplicar | 09 |
| P06 Historial y comprobante muestran el descuento | 12 |
| P07 Banner abre modal; copiar muestra toast | 01–03 |
| N01 Carrito sin Chocolate | 08.5 |
| N02 Chocolate más otro sabor: descuento solo al elegible | 07.5, 10.4 |
| N03 Tamaño no elegible | 08.5 |
| N04 Código vencido | 08.1 |
| N05 Código de otro canal | 08.2 |
| N06 Código inexistente | 08.3 |
| N07 Campo vacío | 06.4 |
| N08 Dos cupones | 09.3 |
| N09 Mismo cupón reaplicado | 09.4 |
| N10 DELIVERYFREE: mensaje corresponde al código | 08 |
| N11 Sin red, tiempo agotado o error 500 | 08.6 |
| N12 Cupón ya usado | 08.4 |
| B01 Cantidad 2 del mismo cup | 10.3 |
| B02 Dos líneas Chocolate con toppings distintos | 10.3 |
| B03 Espacios y minúsculas | 06.3 |
| B04 Emoji, caracteres especiales, longitud máxima, salto de línea | 06.3 |
| B05 Doble toque | 06.7 |
| B06 Cambiar o eliminar ítem tras aplicar | 10 |
| B07 Vencimiento entre aplicar y pagar | 11.2 |
| B08 Recarga en checkout | 11.1 |
| B09 Volver al carrito y regresar | 05.3, 11.1 |
| B10 Pago fallido y reintento | 12.2 |
| B11 Yape, POS y efectivo frente a tarjeta | 07.7 |
| B12 Redondeo y total nunca negativo | 07.5–07.6 |
| B13 Cambio de dirección o delivery | 10.5 |
| B14 Sesión expirada; invitado frente a registrado | 11.4 |
| C01 Portapapeles denegado o no soportado | 03.2 |
| C02 Toast: una vez, se oculta, no tapa el CTA | 03.3 |
| C03 Modal: foco, cierre, gesto atrás, Escape | 02.2 |
| C04 Lector de pantalla en todos los elementos | 13.1 |
| C05 Contraste del tag, banner y error | 04.4, 13.1 |
| C06 Zoom, texto grande y 320 px | 13.2 |
| C07 Términos y condiciones: abrir y volver | 02.5 |
| C08 Teclado, autocompletado y autocapitalización | 06 |
| C09 Consistencia de copy | 13.3 |
| C10 Analítica de eventos | 13.4 |
| S01 Límite de intentos del endpoint | 13.5 |

---

## 6. Fuera de alcance

Diseño de los estados de error faltantes, flujos de Yape, POS y efectivo, reembolsos y cancelaciones, y gestión del cupón desde backoffice. Se listan para que no queden sin dueño.
