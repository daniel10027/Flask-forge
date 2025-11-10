def build_postman(meta):
    items = []
    for m in meta.models:
        base = f"/{m.snake_name}"
        items.append({
            "name": f"{m.class_name} list",
            "request": {"method": "GET", "url": {"raw": f"{{{{baseUrl}}}}{base}"}}}
        )
        items.append({
            "name": f"{m.class_name} create",
            "request": {
                "method": "POST",
                "url": {"raw": f"{{{{baseUrl}}}}{base}"},
                "body": {"mode": "raw", "raw": "{}", "options": {"raw": {"language": "json"}}}
            },
        })
    return {
        "info": {"name": "Generated API", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
        "item": items,
        "variable": [{"key": "baseUrl", "value": "http://localhost:8000"}],
    }
