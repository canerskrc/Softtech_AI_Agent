# AgentFlow | Multi-Agent Orchestration System

**Softtech AI Agent Eğitim Programı — Hafta 5**

AgentFlow, uzmanlaşmış yapay zeka ajanlarının merkezi bir Supervisor tarafından yönetildiği, lokal LLM tabanlı bir Multi-Agent Orchestration uygulamasıdır.

Proje; Retrieval-Augmented Generation (RAG), Tool Calling, Memory, Agent Delegation ve Evaluation mekanizmalarını tek bir mimari altında birleştirir.

## 1. Project Overview

Sistem, kullanıcıdan gelen talepleri analiz ederek ilgili uzman Agent'a yönlendirir. Birden fazla uzmanlık alanı gerektiren taleplerde farklı Agent'ları çalıştırır ve elde edilen sonuçları birleştirir.

Temel yetenekler:

- Multi-Agent Orchestration
- Supervisor-Based Agent Routing
- Agents as Tools
- Local LLM Inference
- Retrieval-Augmented Generation
- Semantic Search and Reranking
- Tool Calling
- Session-Based Memory
- Bounded Graph Execution
- Execution Monitoring
- Automated Agent Evaluation

## 2. Application Architecture

Aşağıdaki diyagram uygulamanın hedef mimarisini göstermektedir.

```mermaid
flowchart TD
    A["User Request"] --> B["Input Guard + Context"]
    B --> C["Planner / Supervisor<br/>Qwen3:4B"]

    C --> D["Knowledge<br/>RAG Worker"]
    C --> E["Operations<br/>Tool Worker"]
    C --> F["General<br/>LLM Worker"]

    D --> G["Bounded Worker Execution"]
    E --> G
    F --> G

    G --> H["Result Validation<br/>Evidence / Status / Failure"]
    H --> I["Final Response"]

    classDef yellow fill:#FCEB9C,stroke:#333333,color:#111111,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I yellow;
```

Mevcut implementasyon Agents as Tools yaklaşımını kullanmaktadır. Supervisor, uzman Agent'ları Tool Calling mekanizması üzerinden çağırır.

Input Guard ve Result Validation katmanları hedef mimarinin parçalarıdır. Mevcut sürümde bu katmanlar bağımsız production bileşenleri olarak uygulanmamıştır.

## 3. Agent Architecture

| Agent | Model | Responsibility |
|---|---|---|
| Supervisor Agent | Qwen3:4B | Routing, delegation ve sonuç birleştirme |
| Knowledge Agent | Qwen3:4B | Kurumsal bilgi ve RAG erişimi |
| Operations Agent | Qwen3:4B | Servis durumlarının sorgulanması |
| Technical Agent | Gemma3:4B | Yazılım mühendisliği ve teknik kavramlar |

### Supervisor Agent

Sistemin orchestration katmanıdır.

- Kullanıcı talebini analiz eder.
- İlgili uzman Agent'ı belirler.
- Gerektiğinde birden fazla Agent çağırır.
- Uzmanlardan gelen sonuçları birleştirir.
- Konuşma bağlamını yönetir.

### Knowledge Agent

Kurumsal dokümanlar üzerinden bilgi retrieval işlemlerini gerçekleştirir.

- Semantic Search
- Vector Similarity Search
- Cross-Encoder Reranking
- Context-Based Generation

### Operations Agent

Servis durumlarını Python Tool'ları üzerinden sorgular.

Mevcut eğitim sürümünde servis durumları örnek veriler üzerinden sağlanmaktadır. Gerçek bir monitoring sistemine bağlı değildir.

### Technical Agent

Yazılım mühendisliği, algoritmalar, tasarım desenleri ve yazılım mimarisi konularında uzmanlaşmış Agent'tır.

## 4. File Dependency Architecture

Uygulamanın Python dosyaları arasındaki temel bağımlılık yapısı aşağıda gösterilmektedir.

```mermaid
flowchart TD
    A["main.py"] --> C["agents.py"]
    B["evaluate.py"] --> C
    C --> D["tools.py"]
    D --> E["rag.py"]
    E --> F[("FAISS Index")]
    E --> G["chunks.json"]

    classDef blue fill:#A5D8F8,stroke:#333333,color:#111111,stroke-width:1px;
    class A,B,C,D,E,F,G blue;
```

## 5. Project Structure

```text
Softtech_AI_Agent/
│
├── Hafta3_RAG/
│   └── vector_db/
│       └── character/
│           ├── index.faiss
│           └── chunks.json
│
└── Hafta5/
    ├── README.md
    ├── main.py
    ├── agents.py
    ├── tools.py
    ├── rag.py
    └── evaluate.py
```

Hafta 5 uygulaması, Hafta 3 kapsamında oluşturulan FAISS altyapısını yeniden kullanmaktadır.

### File Responsibilities

| File | Responsibility |
|---|---|
| main.py | Application entry point, session management ve execution monitoring |
| agents.py | Supervisor ve uzman Agent tanımları |
| tools.py | Tool definitions ve RAG instance management |
| rag.py | Retrieval, reranking ve context-based generation |
| evaluate.py | Automated evaluation ve performance reporting |
| index.faiss | Vector search index |
| chunks.json | Doküman parçalarının saklandığı veri dosyası |

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application Development |
| LangChain | Agent Development |
| LangGraph | Agent Orchestration |
| Ollama | Local Model Serving |
| Qwen3:4B | Supervisor and Tool Calling |
| Gemma3:4B | Technical and RAG Generation |
| Qwen3-Embedding-0.6B | Text Embedding |
| Qwen3-Reranker-0.6B | Semantic Reranking |
| FAISS | Vector Similarity Search |
| Sentence Transformers | Embedding and Reranking |

## 7. RAG Pipeline

Knowledge Agent, Hafta 3 kapsamında geliştirilen RAG altyapısını kullanmaktadır.

```mermaid
flowchart TD
    A["User Question"] --> B["Qwen3 Embedding"]
    B --> C["FAISS Similarity Search"]
    C --> D["Top-K Documents"]
    D --> E["Qwen3 Reranker"]
    E --> F["Ranked Context"]
    F --> G["Gemma3:4B"]
    G --> H["Grounded Response"]

    classDef node fill:#DCE8DF,stroke:#333333,color:#111111;
    class A,B,C,D,E,F,G,H node;
```

RAG Pipeline aşamaları:

1. Kullanıcı sorusunun embedding vektörüne dönüştürülmesi.
2. FAISS üzerinden benzer dokümanların bulunması.
3. Retrieval sonuçlarının Cross-Encoder ile yeniden sıralanması.
4. İlgili dokümanların context olarak hazırlanması.
5. Lokal LLM üzerinden kaynak temelli cevap üretilmesi.

## 8. Resource Management

AgentFlow, ihtiyaç duyulan Agent'ların çağrılması prensibiyle çalışır.

Her Agent için bağımsız bir LLM sunucusu oluşturulmaz. Birden fazla Agent aynı model backend'ini kullanabilir.

### Implemented Mechanisms

| Mechanism | Description |
|---|---|
| Shared Model Backend | Birden fazla Agent'ın aynı model altyapısını kullanması |
| On-Demand Execution | İhtiyaç duyulan Agent'ların çağrılması |
| Lazy Initialization | RAG kaynaklarının ilk ihtiyaç anında yüklenmesi |
| Instance Caching | RAG nesnesinin aynı Python sürecinde yeniden kullanılması |
| Recursion Limit | Graph execution adımlarının sınırlandırılması |
| Latency Monitoring | Workflow çalışma süresinin ölçülmesi |
| Output Token Limit | Model çağrısı başına çıktı uzunluğunun sınırlandırılması |

### Resource Management Boundaries

Model yükleme, inference scheduling ve model residency işlemleri Ollama tarafından yönetilir.

Uygulama seviyesinde global concurrency limit, distributed scheduling, Agent başına timeout ve GPU quota mekanizmaları henüz uygulanmamıştır.

## 9. Installation

Gerekli Python kütüphanelerinin kurulması:

```bash
python -m pip install langchain langgraph langchain-ollama ollama
python -m pip install sentence-transformers faiss-cpu pypdf langchain-text-splitters
```

Lokal LLM modellerinin indirilmesi:

```bash
ollama pull qwen3:4b
ollama pull gemma3:4b
```

Ollama servisinin çalıştığından emin olunmalıdır.

Embedding ve reranker modelleri ilk kullanım sırasında Sentence Transformers üzerinden yüklenir.

Hafta 3 kapsamında oluşturulan `index.faiss` ve `chunks.json` dosyalarının mevcut olması gerekmektedir.

## 10. Execution

Hafta 5 dizinine geçilir.

```bash
cd Hafta5
```

### Component Testing

Bileşenler bağımsız olarak aşağıdaki sırayla test edilebilir.

```bash
python rag.py
python tools.py
python agents.py
```

### Application Execution

```bash
python main.py
```

Normal uygulama kullanımında yalnızca `main.py` dosyasının çalıştırılması yeterlidir.

### Automated Evaluation

```bash
python evaluate.py
```

## 11. Test Scenarios

### Knowledge Agent

```text
Softtech'in Silikon Vadisi iştiraki hangisidir?
```

Expected Agent:

```text
ask_knowledge_agent
```

Expected Answer:

```text
Maxitech
```

### Technical Agent

```text
Dependency Injection nedir?
```

Expected Agent:

```text
ask_technical_agent
```

### Operations Agent

```text
Payment servisinin durumu nedir?
```

Expected Agent:

```text
ask_operations_agent
```

Expected Status:

```text
DEGRADED
```

### Multi-Agent Coordination

```text
Softtech'in Silikon Vadisi iştiraki hangisidir,
payment servisinin durumunu kontrol et ve
Circuit Breaker tasarım desenini açıkla.
```

Expected Agents:

```text
ask_knowledge_agent
ask_operations_agent
ask_technical_agent
```

### Memory Test

```text
User: Softtech'in Silikon Vadisi iştiraki hangisidir?

User: Bu iştirak hakkında daha detaylı bilgi ver.
```

Supervisor'ın önceki konuşma bağlamını kullanarak ikinci soruyu yorumlaması beklenmektedir.

### Hallucination Test

```text
Softtech'in 2030 yılı net kârı nedir?
```

Sistemin kaynaklarda bulunmayan bilgileri üretmemesi beklenmektedir.

## 12. Evaluation Framework

Evaluation modülü, Agent sisteminin davranışını deterministik kontroller üzerinden değerlendirir.

```mermaid
flowchart TD
    A["Test Dataset"] --> B["Evaluation Engine"]
    B --> C["Supervisor Execution"]
    C --> D["Execution Trace"]
    D --> E["Routing Validation"]
    D --> F["Answer Validation"]
    D --> G["Reasoning Leakage Check"]
    D --> H["Latency Measurement"]

    E --> I["Evaluation Report"]
    F --> I
    G --> I
    H --> I

    classDef node fill:#E4E7EC,stroke:#333333,color:#111111;
    class A,B,C,D,E,F,G,H,I node;
```

### Evaluation Metrics

| Metric | Description |
|---|---|
| Routing Accuracy | Doğru uzman Agent'ların seçilme oranı |
| Answer Accuracy | Beklenen anahtar kelimelerin cevapta bulunma oranı |
| Reasoning Compliance | Thinking etiketi içermeyen cevapların oranı |
| Delegation Count | Supervisor tarafından yapılan uzman çağrılarının sayısı |
| Average Latency | Ortalama end-to-end çalışma süresi |
| Overall Pass Rate | Tüm zorunlu kontrolleri geçen testlerin oranı |

Her test bağımsız bir thread ID ile çalıştırılır.

Bu sayede önceki testlerin konuşma geçmişinin sonraki testleri etkilemesi önlenir.

Anahtar kelime tabanlı değerlendirme, semantik doğruluğun tamamını ölçmez. Reasoning kontrolü ise yalnızca tanımlanmış thinking etiketlerini tespit eder.

## 13. Memory Management

Supervisor Agent, LangGraph InMemorySaver mekanizmasını kullanmaktadır.

```python
from langgraph.checkpoint.memory import InMemorySaver
```

Her kullanıcı oturumu benzersiz bir thread ID üzerinden yönetilir.

Mevcut implementasyonda Memory, Python sürecinin yaşam döngüsüyle sınırlıdır. Uygulama kapatıldığında kalıcı konuşma geçmişi korunmaz.

## 14. Engineering Principles

Proje aşağıdaki yazılım ve AI mühendisliği prensipleri temel alınarak geliştirilmiştir.

- Separation of Concerns
- Single Responsibility Principle
- Modular Architecture
- Shared Model Backend
- Lazy Initialization
- Dependency Reuse
- Bounded Execution
- Test Isolation
- Deterministic Evaluation
- Performance Observability

## 15. Production Roadmap

Mevcut uygulama, lokal ortamda Multi-Agent mimarilerini öğrenmek ve deneysel olarak değerlendirmek amacıyla geliştirilmiştir.

Production ortamına geçiş için aşağıdaki geliştirmeler planlanabilir:

| Component | Technology / Approach |
|---|---|
| Distributed Memory | Redis / PostgreSQL |
| Distributed Task Queue | Kafka / RabbitMQ |
| Global Concurrency Control | Distributed Semaphore |
| Resource-Aware Scheduling | Centralized Execution Policy |
| Model Serving | vLLM / NVIDIA Triton |
| Agent Observability | OpenTelemetry / Langfuse |
| Monitoring | Prometheus / Grafana |
| Deployment | Docker / Kubernetes |
| Agent Versioning | Versioned Agent Manifest |
| Security | Input Guardrails / Output Validation |
| Governance | Policy Enforcement / Human Approval |
| Evaluation | Semantic Evaluation / Regression Testing |

## 16. Learning Outcomes

Bu proje tamamlandığında katılımcıların aşağıdaki yetkinlikleri kazanması hedeflenmektedir:

- Multi-Agent sistemlerinin tasarlanması
- Supervisor ve Worker mimarilerinin anlaşılması
- Agent'ların Tool olarak kullanılması
- Lokal LLM entegrasyonu
- RAG altyapısının Agent sistemlerine bağlanması
- Memory ve session yönetimi
- Agent kaynak tüketiminin analiz edilmesi
- Routing ve cevap kalitesinin değerlendirilmesi
- Production Agent mimarilerinin temel gereksinimlerinin anlaşılması

---

## Author

**Caner Şekerci**

AI Engineering | Large Language Models | Agentic Systems

- LinkedIn: https://www.linkedin.com/in/canersekerci/
- GitHub: https://github.com/canerskrc

**Softtech AI Agent Training Program — Week 5**
