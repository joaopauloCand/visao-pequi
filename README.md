# visao_pequi

Projeto ROS 2 para percepção visual no TurtleBot4 com Jetson Orin Nano.

## Estrutura

- `src/visao_pequi`: pacote ROS 2 Python com nós:
	- `sensor_bridge`: subscreve `/oak/rgb/image_raw` e `/oak/stereo/depth` e mantém últimos frames.
	- `vision_node`: nó de visão simulado que publica observações JSON em `/visao_pequi/observations`.
	- `yolo_node`: esqueleto para inferência YOLO (ONNX/TensorRT) — ainda não implementado.
	- `safety_fsm`: FSM de segurança que consome observações JSON e publica `/cmd_vel` e `/iot_siren`.
- `launch/vision_pipeline.launch.py` — launch composto para levantar `sensor_bridge` e `safety_fsm`.
- `config/pipeline.yaml` — parâmetros padrão do pipeline.

## Como testar localmente (sem ROS workspace)

Você pode validar a sintaxe dos módulos Python:

```bash
python -m compileall src/visao_pequi
```

## Próximos passos

- Implementar inferência YOLO e exportação ONNX -> TensorRT.
- Adicionar Dockerfiles para Jetson e desenvolvimento desktop.
- Interfaces com Nav2 e costmap para decisões de risco de navegação.
