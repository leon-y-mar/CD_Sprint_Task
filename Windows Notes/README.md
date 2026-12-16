# Windows Notes

Clon funcional de Notas (iOS/macOS) para Windows. Un solo archivo HTML, sin instalar nada, sin internet.

## Cómo usarlo
1. Copia la carpeta `Windows Notes` a tu PC.
2. Doble clic en **`Abrir Windows Notes.bat`** → se abre como ventana de app en Edge.
   (También puedes abrir `index.html` directo en Edge o Chrome.)
3. Opcional: clic derecho en el ícono de la barra de tareas → *Anclar*.

## Qué hace
- Carpetas, nota fijadas, "Eliminado recientemente" (se vacía solo a los 30 días).
- **Pegar imágenes con Ctrl+V** (capturas con Win+Shift+S, imágenes copiadas de la web), arrastrarlas desde el Explorador o insertarlas con el botón.
- Título / Encabezado / Subencabezado / Cuerpo / Monoespaciado, negrita, cursiva, subrayado, tachado.
- Listas con viñetas, guiones, numeradas y **checklists** con círculos.
- Lista agrupada por fecha (Hoy, Ayer, 7 días, 30 días, meses), búsqueda sin acentos, miniaturas.
- Tema claro/oscuro/sistema, exportar nota a HTML o PDF, copia de seguridad JSON.

## Atajos
| Acción | Atajo |
|---|---|
| Nueva nota / carpeta | Alt+N / Alt+Shift+N |
| Buscar | Ctrl+F |
| Eliminar nota | Ctrl+Supr |
| Título · Encabezado · Subencabezado · Cuerpo | Ctrl+Shift+T · H · J · B |
| Checklist · Monoespaciado | Ctrl+Shift+L · M |

## Importante: dónde viven tus datos
Se guardan en IndexedDB **del navegador con el que lo abres** (Edge vía el .bat). Si lo abres en Chrome verás otra base vacía. Si borras los datos de navegación de Edge, se pierden → usa **··· → Exportar copia de seguridad** de vez en cuando.
