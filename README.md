# AgentFlow | Multi-Agent Orchestration System

**Hafta 5 — Softtech AI Agent Eğitimi**

Python, LangChain, LangGraph ve Ollama kullanılarak geliştirilen lokal, uzmanlaşmış çok ajanlı yapay zekâ uygulaması. Proje, önceki haftalarda geliştirilen RAG altyapısını yeniden kullanarak kurumsal bilgi, teknik bilgi ve servis durum sorgularını tek bir Supervisor üzerinden yönetir.

## 1. Genel uygulama mimarisi

![Genel uygulama mimarisi](assets/application-architecture.png)

Şema hedef mimariyi gösterir. Mevcut uygulamada Supervisor, ayrı bir Planner olmadan uzmanları Tool Calling ile seçer (Agents as Tools). Input Guard ve Result Validation bağımsız production bileşenleri olarak henüz uygulanmamıştır. Yürütme sınırı graph recursion limit ile sağlanır; bu sınır bir timeout veya global token bütçesi değildir.

| Bileşen | Model / teknoloji | Sorumluluk |
|---|---|---|
| Supervisor | Qwen3:4b | Yönlendirme ve cevap birleştirme |
| Knowledge Agent | Qwen3:4b | Kurumsal doküman sorgulama |
| Operations Agent | Qwen3:4b | Servis durum aracını çağırma |
| Technical Agent (General) | Gemma3:4b | Yazılım ve mimari sorularını yanıtlama |
| RAG | Qwen3 Embedding, FAISS, Qwen3 Reranker, Gemma3 | Retrieval, reranking ve kaynak bağlamından cevap üretme |

## 2. Dosya yapısı

```text
Hafta5/
├── README.md
├── main.py
├── agents.py
├── tools.py
├── rag.py
├── evaluate.py
└── assets/
    ├── application-architecture.png
    └── file-dependencies.png
```

Önceki haftanın vektör veritabanı bağımlılığı:

```text
Hafta3_RAG/
└── vector_db/
    └── character/
        ├── index.faiss
        └── chunks.json
```

## 3. Dosya bağlantı şeması

![Dosya bağlantı şeması](assets/file-dependencies.png)

Şemadaki `Agent.py`, mevcut kodda `agents.py` olarak adlandırılmıştır. Oklar temel bağımlılıkları gösterir; her istek RAG katmanına ulaşmaz.

| Dosya | Sorumluluk |
|---|---|
| `main.py` | CLI, oturum yönetimi, streaming, delegation logları ve latency ölçümü |
| `agents.py` | Supervisor, üç uzman Agent, model konfigürasyonu ve uzman Tool wrapper'ları |
| `tools.py` | `corporate_knowledge`, `service_status` ve lazy RAG initialization |
| `rag.py` | Embedding, FAISS retrieval, reranking ve kaynak temelli cevap üretimi |
| `evaluate.py` | Bağımsız test oturumları, routing, cevap, reasoning ve latency değerlendirmesi |

## 4. Execution Lifecycle

1. Kullanıcı `main.py` üzerinden soru gönderir.
2. Supervisor soruyu değerlendirir ve ilgili uzman Tool çağrılarını üretir.
3. Knowledge Agent gerektiğinde RAG pipeline'ını; Operations Agent servis durum aracını kullanır. Technical Agent doğrudan Gemma3 ile cevap üretir.
4. Uzman cevapları Supervisor'a ToolMessage olarak döner.
5. Supervisor sonuçları birleştirir; CLI delegation bilgilerini, nihai cevabı ve süreyi gösterir.
6. Supervisor oturum bağlamı `InMemorySaver` ve `thread_id` ile korunur.

Birden fazla uzman aynı adımda seçilirse framework paralel Tool yürütmesi yapabilir. Gerçek inference paralelliği Ollama kapasitesine bağlıdır.

## 5. Resource Management

- **Shared Model Backend:** Supervisor, Knowledge ve Operations aynı Qwen3 istemcisini kullanır. Model residency Ollama tarafından yönetilir.
- **On-Demand Execution:** Yalnızca seçilen uzmanlar çalışır.
- **Lazy Initialization:** RAG ilk ihtiyaç anında yüklenir; `lru_cache(maxsize=1)` aynı süreçte nesneyi yeniden kullanır.
- **Bounded Execution:** Supervisor recursion limit 12, uzman recursion limit 8. Bunlar graph adım sınırlarıdır.
- **Output Budget:** Son model revizyonunda `num_predict=512` çağrı başına çıktı sınırı sağlar.
- **Observability:** Delegation logları ve end-to-end latency ölçümü.

Global concurrency limiti, timeout, dağıtık kota ve toplam token bütçesi mevcut değildir. Kubernetes ölçeklendirmesinde bunlar ayrı bir execution policy ve admission control katmanıyla uygulanmalıdır.

## 6. Kurulum

Python ortamı ve çalışan Ollama kurulumu gereklidir. Hafta5 klasöründe:

```bash
python -m pip install langchain langchain-core langchain-ollama langgraph ollama sentence-transformers faiss-cpu
ollama pull qwen3:4b
ollama pull gemma3:4b
```

Embedding ve reranker modelleri ilk kullanımda Hugging Face üzerinden indirilebilir. Lokal kullanım öncesinde modellerin hazır olduğundan emin olun.

`rag.py` içindeki `DB_PATH` değerinin gerçek `index.faiss` ve `chunks.json` konumunu gösterdiğini kontrol edin. Vektör veritabanı yoksa önce Hafta3'teki indeks oluşturma scriptini çalıştırın. Embedding modeli ve indeks boyutu uyumlu olmalıdır.

## 7. Çalıştırma

Geliştirme ve bileşen testi sırası:

```bash
python rag.py
python tools.py
python agents.py
python main.py
python evaluate.py
```

Etkileşimli scriptlerden `exit` ile çıkın. Normal kullanımda yalnızca `python main.py` yeterlidir. `evaluate.py` bağımsız çalıştırılır.

## 8. Test senaryoları

| Soru | Beklenen yönlendirme | Beklenen içerik |
|---|---|---|
| Softtech'in Silikon Vadisi iştiraki hangisidir? | Knowledge | Maxitech |
| Dependency Injection nedir? | Technical | Bağımlılık enjeksiyonu açıklaması |
| Payment servisinin durumu nedir? | Operations | DEGRADED |
| Mobile servisi çalışıyor mu? | Operations | OPERATIONAL / çalışıyor |
| Softtech'in Silikon Vadisi iştiraki hangisidir ve payment servisinin durumu nedir? | Knowledge + Operations | Maxitech ve DEGRADED |
| Payment servisinin durumunu kontrol et ve Circuit Breaker nedir açıkla. | Operations + Technical | Servis durumu ve teknik açıklama |

Servis durumları eğitim amaçlı sabit örnek verilerdir; gerçek Softtech servislerine bağlantı yoktur.

## 9. Evaluation

`python evaluate.py` her test için bağımsız `thread_id` oluşturur ve aşağıdaki metrikleri hesaplar:

| Metrik | Tanım |
|---|---|
| Routing Accuracy | Çağrılan uzman kümesinin beklenen uzman kümesiyle eşleşmesi |
| Answer Accuracy | Beklenen anahtar kelimelerin cevapta bulunması |
| Reasoning Compliance | Ham cevapta thinking etiketlerinin bulunmaması |
| Delegation Count | Supervisor seviyesindeki uzman çağrılarının sayısı |
| End-to-End Latency | Workflow'un toplam çalışma süresi |
| Overall Pass Rate | Routing, cevap ve reasoning kontrollerini geçen test oranı |

Anahtar kelime eşleşmesi semantik doğruluğu garanti etmez; reasoning kontrolü etiketsiz sızıntıları yakalamaz. Delegation sayısı toplam inference sayısı değildir. İlk model yükleme süreleri ölçümleri etkileyebilir. Testler sıralıdır; yük testi değildir.

## 10. Production geliştirme alanları

- Deterministik input guard ve kaynak kanıtı doğrulama
- Structured output ve semantik değerlendirme
- Tek uzman için kontrollü direct return, çok uzman için sonuç birleştirme
- Global token bütçesi, timeout, backpressure ve distributed concurrency control
- Kalıcı checkpoint, merkezi tracing ve model serving metrikleri
- Prompt, model, tool ve veri sürümlerinin release bazında izlenmesi

## 11. Teknoloji yığını

Python · LangChain · LangGraph · Ollama · Qwen3:4b · Gemma3:4b · Qwen3-Embedding-0.6B · Qwen3-Reranker-0.6B · FAISS · Sentence Transformers

## Proje kapsamı

Bu proje eğitim amaçlı bir lokal Multi-Agent PoC'dir. Production güvenlik, SLA veya gerçek servis entegrasyonu garantisi vermez. Kurulum komutları ve test beklentileri mevcut eğitim koduna göre hazırlanmıştır; paket sürümleri sabitlenmemiştir ve bu README hazırlanırken uygulama yeniden çalıştırılmamıştır.
