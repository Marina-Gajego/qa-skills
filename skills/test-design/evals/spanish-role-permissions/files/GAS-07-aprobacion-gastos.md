# GAS-07 — Aprobación de rendiciones de gastos

Como aprobador, quiero aprobar o rechazar las rendiciones de gastos de mi equipo para que Finanzas pueda reembolsarlas.

## Reglas
- R1 — Un empleado envía una rendición (estado "Enviada").
- R2 — El aprobador del equipo puede aprobar o rechazar rendiciones de hasta 5.000 MXN de su propio equipo.
- R3 — Rendiciones de más de 5.000 MXN aprobadas por el aprobador pasan a "Pendiente Finanzas"; solo un usuario de Finanzas puede aprobarlas o rechazarlas.
- R4 — Nadie puede aprobar su propia rendición.
- R5 — Al rechazar, el comentario es obligatorio ("Indica el motivo del rechazo").
- R6 — Rendiciones aprobadas quedan en "Aprobada" y no pueden editarse.

## Pantalla (prototipo)
Bandeja "Por aprobar" con la lista de rendiciones (empleado, fecha, monto, estado) y, en el detalle, los botones "Aprobar" y "Rechazar". El botón "Aprobar" no aparece en las rendiciones propias.
