# Sample infrastructure: "parcelhub" (fictional)

A small, fictional parcel-tracking product on one US hyperscaler, written the way many real teams write it: some open building blocks
(containers on Kubernetes, PostgreSQL, S3-style object storage) mixed with convenient proprietary services (queues, NoSQL, serverless
functions, workflow engine, managed identity, managed LLM). It is **not** a reference architecture and it is never deployed; the labs
only read these files. Any resemblance to a real product is accidental.

- `terraform/` - the infrastructure as code (AWS provider syntax, never applied)
- `app/` - the application code that talks to those services (Python, boto3 / OpenAI-compatible client)
