# Dynamo Estados — Viktor Raúl Hernández Vargas
**Matrícula:** Al03003728 | Universidad Tecmilenio

Pipeline AWS que lee datos desde **DynamoDB tabla EstadosMX**, genera reportes y los despliega en S3.

## Estructura del repositorio

```
dynamo-estados-viktor/
  app/
      index.html       página web que muestra los datos desde DynamoDB
      logo.png         logo Universidad Tecmilenio
  Estados.txt          datos originales de los 32 estados
  convertir.py         convierte Estados.txt a JSON formato DynamoDB
  procesar.py          lee DynamoDB y genera resultado.txt y resultado.json
  buildspec.yml        instrucciones para AWS CodeBuild
  .gitignore
  README.md
```

## Flujo completo

```
Estados.txt
    │
    ▼
convertir.py ──► estados_dynamo.json ──► DynamoDB (carga manual)
                                              │
                                              ▼
GitHub ──► CodePipeline ──► CodeBuild ──► procesar.py
                                              │
                                        resultado.txt
                                        resultado.json
                                        backup.log
                                              │
                                              ▼
                                          S3 Bucket
                                              │
                                              ▼
                                         index.html
```

## Comandos locales

```bash
py convertir.py          genera estados_dynamo.json
```

## Recursos AWS

| Recurso | Nombre |
|---------|--------|
| Bucket S3 | dynamo-estados-viktor-2026 |
| Tabla DynamoDB | EstadosMX |
| CodeBuild | dynamo-estados-viktor-build |
| Pipeline | dynamo-estados-viktor-pipeline |
| Rol IAM | codebuild-dynamo-estados-viktor-role |
