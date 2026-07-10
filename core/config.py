"""应用配置管理"""
import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional


@dataclass
class AppConfig:
    """应用配置"""
    # 源目录
    source_dirs: List[str] = field(default_factory=list)
    # 输出目录
    output_dir: str = ""
    # 监控目录
    watch_dirs: List[str] = field(default_factory=list)
    
    # 分类类别
    categories: List[str] = field(default_factory=lambda: [
        "人像", "风光", "建筑", "动物", "美食", "交通工具", "夜景", "其他"
    ])
    
    # CLIP分类的英文提示词（CLIP对英文理解更好）
    category_prompts: Dict[str, List[str]] = field(default_factory=lambda: {
        "人像": [
            "a photo of a person", "a portrait", "a selfie", 
            "a photo of people", "a face", "a human",
            "a man", "a woman", "a boy", "a girl",
            "a couple", "a group of people",
            "a headshot", "a close-up of a face",
            "a person standing", "a person sitting",
            "a young person", "an old person",
            "a baby photo", "a family photo",
            "a wedding photo", "a group photo",
            "a person with long hair", "a person with short hair",
            "a man with beard", "a woman with makeup"
        ],
        "风光": [
            "a landscape", "a nature photo", "a mountain",
            "a sea", "an ocean", "a sky", "outdoor scenery",
            "a beautiful landscape", "a panoramic view",
            "a sunset", "a sunrise", "a forest", "a beach", "a lake",
            "a river", "a waterfall", "a valley", "a field",
            "a countryside", "a garden", "a park", "a scenic view",
            "a hill", "a cliff", "a desert", "a snow mountain",
            "a road with scenery", "a mountain road", "a coastal road",
            "a path in nature", "a trail", "a winding road"
        ],
        "建筑": [
            "a building", "a house", "an architecture",
            "a church", "a tower", "a skyscraper",
            "a cityscape", "an urban scene", "a bridge",
            "a castle", "a palace", "a temple",
            "a modern building", "an old building"
        ],
        "动物": [
            "an animal", "a cat", "a dog", "a bird",
            "a pet", "wildlife", "a horse", "a fish",
            "a butterfly", "an insect",
            "a lion", "a tiger", "an elephant",
            "a panda", "a bear", "a rabbit"
        ],
        "美食": [
            "food", "a meal", "a dish", "a plate of food",
            "cooking", "fruit", "a dessert", "a cake",
            "a drink", "coffee", "breakfast", "dinner",
            "a pizza", "sushi", "noodles", "a steak",
            "a hamburger", "a sandwich", "a salad"
        ],
        "交通工具": [
            "a car on the road", "a moving vehicle", "an airplane flying",
            "a train on tracks", "a bicycle being ridden", "a motorcycle",
            "a boat on water", "a truck on highway", "a bus on street",
            "a helicopter in the air", "a car driving", "a vehicle close-up",
            "a car interior", "a car exterior", "a parked car",
            "a racing car", "a sports car", "a SUV"
        ],
        "夜景": [
            "a night photo", "a dark scene", "a night city",
            "neon lights", "an evening photo",
            "a night sky", "stars", "a night street",
            "a city at night", "lights in the dark"
        ],
        "其他": [
            "an object", "an item", "a thing",
            "a still life", "an abstract photo",
            "text", "a document", "a screenshot"
        ]
    })
    
    # 人脸识别阈值
    face_similarity_threshold: float = 0.6
    # 场景相似度阈值
    scene_similarity_threshold: float = 0.85
    
    # 主题
    theme: str = "light"  # light / dark
    
    # 支持的图片格式
    supported_formats: List[str] = field(default_factory=lambda: [
        ".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp", ".tiff", ".tif", ".heic",
        # RAW格式
        ".nef",   # 尼康
        ".cr2",   # 佳能
        ".cr3",   # 佳能
        ".arw",   # 索尼
        ".raf",   # 富士
        ".dng",   # Adobe通用
        ".raw",   # 通用
        ".orf",   # 奥林巴斯
        ".rw2",   # 松下
        ".pef",   # 宾得
        ".srw",   # 三星
    ])
    
    def save(self, path: Optional[str] = None):
        """保存配置到文件"""
        if path is None:
            path = str(Path.home() / ".image_classifier" / "config.json")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, ensure_ascii=False, indent=2)
    
    @classmethod
    def load(cls, path: Optional[str] = None) -> "AppConfig":
        """从文件加载配置"""
        if path is None:
            path = str(Path.home() / ".image_classifier" / "config.json")
        if not Path(path).exists():
            return cls()
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(**data)


# 全局配置实例
config = AppConfig()
