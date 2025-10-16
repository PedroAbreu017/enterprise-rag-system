from pathlib import Path

templates_dir = Path('./templates')
print(f'Pasta templates existe: {templates_dir.exists()}')
print(f'Conteúdo: {list(templates_dir.iterdir())}\n')

for item in templates_dir.iterdir():
    if item.is_dir():
        config_path = item / 'config.json'
        prompts_path = item / 'prompts.yaml'
        print(f'{item.name}:')
        print(f'  - config.json: {config_path.exists()}')
        print(f'  - prompts.yaml: {prompts_path.exists()}')
        print(f'  - knowledge/: {(item / "knowledge").exists()}')
        print()