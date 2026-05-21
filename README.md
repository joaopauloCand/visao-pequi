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

## Docker (Desenvolvimento e Jetson)

Arquivos:

- `docker/Dockerfile.desktop` — imagem leve para desenvolvimento local (Python, dependências do `requirements.txt`).
- `docker/Dockerfile.jetson` — template para Jetson (base NVIDIA L4T com CUDA/TensorRT); editar `ARG BASE_IMAGE` para o tag disponível no seu dispositivo.
- `docker/docker-compose.yml` — compose para levantar o ambiente de desenvolvimento com network host e bind-mount do workspace.

Exemplo de uso (a partir do diretório `docker`):

```bash
# build imagem desktop
docker build -f Dockerfile.desktop -t visao_pequi:desktop ..

# rodar container (host network para ROS e dispositivos)
docker run --rm -it --network host -v "$(pwd)/..:/workspace" visao_pequi:desktop
```

No Jetson, prefira usar uma imagem oficial NVIDIA (NVIDIA NGC/L4T) e adicionar os pacotes do ROS 2 Humble e TensorRT conforme a imagem base escolhida.

Aviso: Para acessar dispositivos de câmera USB ou hardware específico no Jetson, o container deve ser privilegiado e usar `--device` conforme necessário.

## Teste rápido no simulador

Para rodar a versão testável no simulador (Gazebo/Ignition ou qualquer ambiente que publique `/oak/rgb/image_raw`):

1. Crie um workspace ROS 2 e copie este repositório para `src/`:

```bash
# dentro do ROS 2 (Humble) workspace
mkdir -p ~/ros2_ws/src
cp -r /path/to/visao_pequi ~/ros2_ws/src/
cd ~/ros2_ws
```

2. Instale dependências Python do projeto (opcional dentro do container):

```bash
pip install -r src/visao_pequi/requirements.txt
```

3. Build e fonte do workspace:

```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select visao_pequi
source install/setup.bash
```

4. Rodar o pipeline mínimo (sensor + FSM) — em simulação você pode publicar fake images ou usar um plugin de câmera:

```bash
ros2 launch visao_pequi vision_pipeline.launch.py
```

5. Alternativas para testar o detector simulado e a FSM:

- Rodar o nó simulado manualmente:

```bash
ros2 run visao_pequi vision_node
```

- Ou rodar o `yolo_node` (irá usar ONNX se `model_path` parâmetro estiver setado, senão simula):

```bash
ros2 run visao_pequi yolo_node --ros-args -p simulate:=True -p simulate_label:=person -p simulate_distance_m:=1.2
```

6. Verificar publicações:

```bash
ros2 topic echo /visao_pequi/observations
ros2 topic echo /cmd_vel
ros2 topic echo /iot_siren
```

Isso permite validar a lógica da FSM em simulador sem depender de aceleração TensorRT. Quando quiser, eu adiciono os scripts de conversão PyTorch->ONNX e um guia para gerar engine TensorRT no Jetson.

