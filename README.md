# visao_pequi

Base inicial do projeto ROS 2 para percepção visual na Jetson Orin Nano com TurtleBot4.

## Estrutura inicial

- `src/visao_pequi`: pacote ROS 2 Python
- `launch`: arquivos de launch
- `config`: parâmetros do pipeline

## Próximos passos

1. Validar leitura dos tópicos da OAK-D.
2. Integrar inferência YOLO/TensorRT.
3. Implementar fusão espacial e FSM de segurança.
