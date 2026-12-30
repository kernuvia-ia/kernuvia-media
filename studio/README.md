# Kernuvia Studio — piloto 05

Prueba original de infografía animada. No utiliza los clips ni activos de los vídeos de referencia. El ejemplo de cuotas es ficticio; las cantidades anuales son 12,99 × 12 = 155,88 y 29,90 × 12 = 358,80; total 514,68 EUR. No implica ahorro garantizado.

## Reproducir
Node.js 22+; FFmpeg; Python 3; Piper 1.9.3; faster-whisper 1.2.1; numpy. Instalar dependencias con `npm ci` y Python en entorno virtual. Descargar localmente los pesos de [Sharvard Medium](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/sharvard/medium) y [faster-whisper-base](https://huggingface.co/Systran/faster-whisper-base). El archivo de configuración ONNX debe acompañar al modelo. El locutor 1 es femenino.

`PIPER_MODEL=/ruta/es_ES-sharvard-medium.onnx WHISPER_MODEL=/ruta/faster-whisper-base python prepare.py`

`npx remotion render src/index.tsx KernuviaPilot05 piloto-05.mp4 --codec=h264 --crf=20 --pixel-format=yuv420p --concurrency=4`

En esta primera versión el contenido gráfico está implementado como componentes React parametrizables parcialmente; el siguiente paso es externalizar títulos, datos e iconos de cada escena. La preparación alinea las palabras con Whisper y usa estimación local para las no reconocidas. Revisar visualmente y escuchar antes de publicar. No se incluye workflow automático ni integración Buffer hasta aprobación.

## Atribución y licencias
Voz Piper es_ES-sharvard-medium, locutora 1. Datos Sharvard: University of Edinburgh, [dataset](https://datashare.ed.ac.uk/handle/10283/574), CC BY 3.0 según [ficha del modelo](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_ES/sharvard/medium/MODEL_CARD). Mantener atribución en la descripción; comprobar condiciones de los modelos y dependencias antes de publicación. Remotion: uso personal comercial bajo [licencia gratuita aplicable](https://www.remotion.dev/docs/license/faq). No se ha contratado ningún servicio. No hay música ni efectos sonoros de terceros.
