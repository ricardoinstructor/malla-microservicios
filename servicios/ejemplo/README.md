# Servicio de ejemplo (`ejemplo`)

Microservicio ya fusionado en `main` que sirve como referencia y como primera
tarjeta verde de la central. **No lo modifiques**: tu pull request solo puede
tocar `servicios/<tu-slug>/`.

- Endpoint de saludo: `GET /saludo`
- Endpoint de salud: `GET /health`
- Contrato completo: [`docs/CONTRATO.md`](../../docs/CONTRATO.md)
- Plantilla para crear el tuyo: `plantillas/microservicio/`

Para generar tu microservicio desde la raíz del repositorio:

```bash
python3 scripts/crear_servicio.py <tu-slug> --github <tu-usuario-github>
```
