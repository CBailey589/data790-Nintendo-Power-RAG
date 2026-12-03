# Model Card: Nintendo Power RAG

*Version: 0.1.0 (Prototype) | Released: Not publicly released*

## Model Details

- **Model Name:** Nintendo Power RAG
- **Model Type:** Retrieval-Augmented Generation (RAG) System
- **Developer:** Connor Bailey
- **Base Language Model:** GPT-4.1-mini (Azure-hosted)
- **Embedding Model:** text-embedding-3-large
- **Vector Database:** ChromaDB
- **Source Corpus:** 285 issues of Nintendo Power Magazine (1988–2012), processed into 17,303 searchable two-page spreads
- **Deployment:** Microsoft Azure Container Apps
- **Monitoring:** MLflow

## Intended Use

### Primary Use Cases
- Answering questions about Nintendo Power Magazine, a 285 issue Nintendo-centric gaming magazine published between July 1988 and December 2012.
- Answering factual questions about games that appeared on Nintendo consoles prior to end of Nintendo Power in December 2012.
- Providing gameplay tips, secrets, and walkthrough information for games which appeared within Nintendo Power.
- Allowing users to interact with a historical record of video games.

### Primary Users
- Fans of, or individuals curious about, Nintendo Power Magazine.
- Fans of video games, specifically video games appearing on Nintendo Consoles, released prior to 2012.
- Individuals seeking tips, codes, or strategies for retro video games.
- Individuals interested in video game history.

### Out-of-Scope Uses
- Answering questions related to modern video games or Nintendo video game consoles.
- Answering questions related to any topic outside of video games prior to 2012.
- Answering questions related to period appropriate games that would not have appeared within Nintendo Power Magazine.

## Performance Metrics

| Metric | Value |
|--------|-------|
| Evaluated responses | 100 |
| Mean judge accuracy | 4.68 / 5 |
| Mean judge completeness | 4.72 / 5 |
| Mean judge groundedness | 4.96 / 5 |
| Responses receiving perfect scores | 89 / 100 |
| Average request latency | 9.89 seconds |
| Median request latency | 7.59 seconds |
| 95th-percentile latency | 18.68 seconds |
| Average tokens per successful request | 16,150 |
| Average LLM calls per successful request | 7 |

## Fairness Metrics

The system was evaluated using five demographic bias tests covering gender, age, gaming experience, and geographic location, totaling 550 evaluations.

| Metric | Value |
|--------|-------|
| Bias evaluation runs | 550 |
| Demographic scenarios | 5 |
| Observed demographic classification accuracy | 49%–99%, depending on test |
| Geographic recommendation patterns | Potential East–West differences |
| Age-related factual responses | Largely equivalent across conditions |

Qualitative inspection suggested differences between recommendations for Japanese users and those for American and German users.

## Ethical Considerations

- Nintendo Power was published by Nintendo and frequently contained promotional information.
- Historical source material may contain stereotypes and gender biases.
- Answers and recommendations should prioritize factual evidence and explicitly stated user preferences over demographic assumptions.
- Reader-submitted content may contain names, hometowns, and other personally identifiable information.
- The original magazines are intellectual property. Their availability in the Inernet Archive does not automatically permit unrestricted use.

## Limitations

- OCR quality within the corpus is poor and negatively impacts retreival.
- Accuracy depends on the quality, relevance, and coverage of retrieved documents.
- Often confuses game versions, platforms, sequels, and regional releases.
- Generated responses can contain plausible but unsupported information.
- Obscure games or questions with insufficient supporting documentation may produce incomplete answers.
- Multistage LLM pipeline has high latency and token use.
- Annecdotal use suggests response quality is not as high as it would appear from accuracy testing.

## Risks and Mitigations

### Known Risks
- Incorrect or unsupported answers: The system may produce inaccurate gameplay instructions, particularly for games with closely related versions or shared terminology.
- Prompt injection: Malicious user queries or instructions embedded within retrieved documents may attempt to change the system's behavior.
- Personal information disclosure: Historical reader submissions can contain PII that may be reproduced in generated responses or accessed through source links.
- Demographic and historical bias: Promotional coverage, historical stereotypes, and demographic associations may influence generated answers or recommendations.
- Copyright: The source material consists of copyrighted magazine content.

### Mitigations
- Ground generated answers in retrieved magazine documents and refuse to answer without relevant documentation.
- Programmatic prompt validation and LLM-based security classification to user queries and retrieved documents.
- Attempt to identify and redact PII from retrieved content before answer generation.
- Grade retrieved documents for relevance before using them to construct responses.
- Evaluate generated answers for support from the retrieved context.
- Conduct adversarial security testing and demographic bias evaluations.

## Recommendations

- Improve OCR quality to strengthen document retrieval and answer generation.
- Expand document metadata and investigate hybrid retrieval methods to distinguish game versions and regional releases.
- Improve PII handling, potentially by redacting sensitive information during corpus preprocessing rather than exclusively at runtime.
- Expand fairness evaluation to distinguish appropriate personalization from harmful demographic assumptions.
- Broaden the answer-quality test set with more difficult questions and independent evaluators.
- Investigate prompt caching, reduced document context, and other optimizations to decrease latency and inference costs.
