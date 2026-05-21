from setuptools import find_packages, setup

package_name = "visao_pequi"

setup(
    name=package_name,
    version="0.0.1",
    packages=find_packages(exclude=("test",)),
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
        (f"share/{package_name}/launch", ["launch/vision_pipeline.launch.py"]),
        (f"share/{package_name}/config", ["config/pipeline.yaml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="visao_pequi",
    maintainer_email="dev@example.com",
    description="Perception, depth fusion and safety control for TurtleBot4",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "sensor_bridge = visao_pequi.sensor_bridge:main",
            "safety_fsm = visao_pequi.safety_fsm:main",
            "vision_node = visao_pequi.vision_node:main",
            "yolo_node = visao_pequi.yolo_node:main",
        ],
    },
)
