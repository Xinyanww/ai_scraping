# Prompt Selection and AI Response Collection Methodology

## Goal

The task asks for the top 10 shopping-related prompts submitted by users to AI tools such as ChatGPT, Google AI Mode, and Claude. It also asks for the quality of the sources used to identify those prompts, followed by repeated API collection and simple text statistics.

I treat this as a prompt-selection and response-auditing task. Because private user-level prompt logs from ChatGPT, Google AI Mode, and Claude are not publicly available, I do not claim that the final ten prompts are exact verbatim entries from a platform-level prompt ranking. Instead, I identify representative high-frequency shopping prompt types and operationalize them into standardized prompts for repeated API collection.

The prompt-selection process is source-driven. I use different sources for different parts of the problem: AI shopping functionality, observed ChatGPT usage behavior, shopping-query categories, Google Shopping interest, and external validation of consumer AI-shopping behavior.

---

## Method Overview

```mermaid
flowchart TD
    A[Private AI prompt logs are not publicly available] --> B[Define AI shopping use cases<br/>Google AI Mode Shopping]
    B --> C[Validate AI use context<br/>OpenAI/NBER ChatGPT usage study]
    C --> D[Refine prompt structure<br/>Profound shopping-prompt analysis]
    D --> E[Select product categories<br/>Amazon ESCI shopping queries]
    E --> F[Cross-check category and brand interest<br/>Google Trends Shopping]
    F --> G[Validate final prompt wording<br/>Semrush and Similarweb buyer-journey studies]
    G --> H[Operationalize 10 standardized prompts]
    H --> I[Collect API responses<br/>10 prompts × 10 runs = 100 JSON files]
    I --> J[Compute statistics<br/>word count, brand count, feature count]
```

This sequence matters. I do not use all sources in the same way. Google AI Mode defines what AI shopping can do. OpenAI/NBER establishes that users ask AI systems for information, advice, products, and decision support. Amazon ESCI and Google Trends help select concrete product categories. Semrush and Similarweb are used after prompt drafting to check whether the final wording matches how consumers actually use AI during shopping.

---

## Source Layer 1: Google AI Mode Shopping Defines the Shopping Use Cases

Google’s AI Mode Shopping documentation is the starting point because it describes what AI shopping is designed to support. Google says that AI Mode Shopping combines Gemini capabilities with the Shopping Graph to help users browse for inspiration, think through considerations, and narrow down products. Google also states that the Shopping Graph contains more than 50 billion product listings with details such as reviews, prices, color options, and availability, and that more than 2 billion listings are refreshed every hour.

This source helps define the functional scope of shopping prompts. It suggests that shopping prompts are not only simple product searches. They often involve:

| AI shopping function | Prompt implication |
|---|---|
| Browse for inspiration | Product discovery and broad recommendations |
| Think through considerations | Feature-based evaluation |
| Narrow down products | Comparison and shortlisting |
| Use reviews, prices, availability, and variants | Price-aware and review-aware decision-making |
| Agentic checkout / price tracking | Budget constraints and purchase timing |

The travel bag example in Google’s documentation is especially useful. The user does not only ask for a bag; they ask for a bag for a specific trip, weather context, and use case. Google’s system then reasons about waterproofing, long walking days, and easy-access pockets. This supports a prompt structure like:

```text
product category + use case + context + constraint + desired features
```

For this reason, the final prompts are not written as vague requests such as:

```text
What should I buy?
```

They are written as concrete shopping questions such as:

```text
What are the best travel backpacks for a rainy city trip and long walking days?
```

---

## Source Layer 2: OpenAI/NBER Shows That Product Queries Fit Real ChatGPT Use

Google’s documentation describes the product design of AI shopping. To connect this to actual AI use, I use the OpenAI/NBER working paper *How People Use ChatGPT*.

The study analyzes large-scale consumer ChatGPT usage and classifies user messages into categories such as Asking, Doing, and Expressing. Asking accounts for roughly half of user messages and refers to requests for information or advice that help users make decisions. The study also identifies Practical Guidance, Seeking Information, and Writing as the dominant use categories. Importantly for this task, the paper’s taxonomy includes product-related information seeking, including purchasable products.

This supports treating shopping prompts as a real AI-use category. A shopping prompt is usually an Asking interaction: the user asks for information, advice, or comparison to support a purchase decision.

However, this source does not provide a ranked list of exact shopping prompts. I therefore use it to justify the broader use context, not to generate the final prompt strings directly.

---

## Source Layer 3: Profound Helps Refine Prompt Structure

I also use Profound’s analysis of ChatGPT shopping prompts as a supplementary source for prompt structure. This source is not treated as a core dataset because it is commercial research and does not provide fully open raw data. Its value is that it directly discusses shopping prompts and distinguishes open-ended prompts from brand-direct prompts.

The examples it gives, such as “best business laptops with strong battery life” and “lightweight running shoes for flat feet,” support a need-based format. These examples are not only brand terms. They combine product category, use case, and feature constraint.

This supports the decision to write prompts in an open-ended and constraint-rich format, for example:

```text
What are the best running shoes for flat feet and daily training?
```

rather than:

```text
Nike shoes
```

---

## Source Layer 4: Amazon ESCI Grounds Product Categories in Observable Shopping Queries

After defining AI shopping functions and prompt structure, I use the Amazon Shopping Queries / ESCI dataset to ground product categories in observable shopping behavior.

The dataset is released by Amazon Science and contains shopping queries, product results, and query-product relevance labels. The ESCI labels are:

- Exact
- Substitute
- Complement
- Irrelevant

This is useful because product search is not just keyword matching. It requires understanding whether a product exactly matches the user’s intent, is a substitute, is a complement, or is irrelevant. This maps naturally to AI shopping tasks such as recommending, comparing, finding alternatives, and narrowing down options.

For category selection, I performed a simple query-level analysis:

1. Read the Amazon ESCI examples file.
2. Filter to `product_locale == "us"`.
3. Deduplicate query strings.
4. Obtain 97,345 unique English shopping queries.
5. Count unique queries matching candidate product-category keywords.

The strongest candidate categories included phones, shoes, laptops, cameras, TVs, tablets, backpacks, headphones, water bottles, smartwatches, and mattresses. For example, the keyword-based counts included 2,327 phone-related queries, 1,750 shoe-related queries, 588 laptop-related queries, 534 TV-related queries, 428 backpack-related queries, 384 headphone-related queries, 264 smartwatch-related queries, and 257 mattress-related queries.

I did not mechanically select the ten highest-count categories. Some high-count categories were too broad, and some lower-count categories were better suited to the downstream statistics. The final categories needed to satisfy four conditions:

1. The category appears in observable shopping-query data.
2. The category is suitable for AI recommendation or comparison.
3. The response is likely to mention brands.
4. The response is likely to mention product features.

This matters because the task later asks for brand counts and product-feature counts in each AI response.

---

## Source Layer 5: Google Trends Shopping Cross-Checks Category and Brand Interest

I use Google Trends as a supplementary validation source, with the search property set to Google Shopping, the geography set to Worldwide, and the time range set to the past 12 months.

This source does not show AI prompt logs. It shows relative Google Shopping search interest. I use it only to cross-check whether the selected categories and brands are active in shopping search.

The observed Google Shopping trends supported several selected categories:

| Google Trends signal | Prompt category supported |
|---|---|
| Samsung, iPhone, Apple, Xiaomi, Vivo | Smartphone |
| Shoes, Nike, Adidas, Puma | Running shoes |
| Sony, Sony WH-1000XM5 | Noise-cancelling headphones |
| Back-to-school sales/deals | Laptop for students / budget shopping |
| Amazon, Walmart, Best Buy | General purchase intent |

This adds a category-level check that the selected topics are not arbitrary.

---

## Source Layer 6: Semrush and Similarweb Validate the Final Prompt Wording

After selecting categories and drafting the standardized prompts, I use consumer-journey evidence as an external validation layer. This step does not generate new prompts. It checks whether the final wording resembles how consumers use AI tools during shopping.

Semrush’s buyer-journey study is useful here because it directly surveys consumers who use AI for product research. The study reports that consumers use AI to narrow down choices, discover products, compare products they are already considering, and make final purchase decisions. It also reports that many users specify constraints upfront, such as a budget, required feature, compatibility need, or use case.

This validates several design choices in the final prompts:

| Prompt design choice | Validation logic |
|---|---|
| “What are the best...” wording | Matches recommendation-oriented AI shopping behavior |
| Budget constraints | Matches users specifying constraints upfront |
| Feature constraints | Matches required-feature shopping queries |
| Use cases such as commuting, college, pet hair, or flat feet | Matches specific-use-case shopping behavior |
| Product comparison and narrowing | Matches AI use for shortlisting and evaluation |

Similarweb’s discussion of the AI-assisted consumer journey provides additional support. It frames conversational AI as part of pre-purchase research, product discovery, comparison, evaluation, and purchase decision support. This is consistent with the final prompts, which are designed as pre-purchase research questions rather than checkout commands.

---

## Prompt Operationalization

I separate source-supported components from operational details.

The source-supported components are:

1. the shopping use case;
2. the product category;
3. the open-ended recommendation structure;
4. the need for constraints, features, comparison, or budget.

Some details, such as exact budget thresholds, are operational choices. For example, `$800` in the smartphone prompt is not treated as evidence that `$800` is the most common user budget. It is a standardized constraint used to make the prompt concrete and to make API responses more comparable across repeated runs.

The final prompts intentionally use a consistent recommendation-oriented format, especially “What are the best...”. This keeps the repeated API collection comparable across categories. The prompts still vary by product category, user need, budget, use case, and product features, which are the dimensions needed for brand and feature extraction.

---

## Final Ten Standardized Prompts

| Prompt ID | Category | Standardized prompt | Source rationale |
|---|---|---|---|
| P01 | Smartphone | What are the best smartphones under $800 for battery life and camera quality? | Supported by ESCI phone queries and Google Trends interest in Samsung, iPhone, Apple, Xiaomi, and Vivo. |
| P02 | Running shoes | What are the best running shoes for flat feet and daily training? | Supported by ESCI shoes/running shoes queries and Google Trends interest in shoes, Nike, Adidas, and Puma. |
| P03 | Laptop | What are the best laptops for college students under $1,000? | Supported by ESCI laptop queries and Google Trends back-to-school shopping interest. |
| P04 | Noise-cancelling headphones | What are the best noise-cancelling headphones under $300 for commuting and long flights? | Supported by ESCI headphone queries and Google Trends interest in Sony WH-1000XM5. |
| P05 | TV | What are the best 55-inch TVs for streaming movies and sports? | Supported by ESCI TV queries and suitability for feature-based product comparison. |
| P06 | Travel backpack | What are the best travel backpacks for a rainy city trip and long walking days? | Supported by ESCI backpack queries and Google AI Mode’s travel bag example. |
| P07 | Smartwatch | What are the best smartwatches for fitness tracking and long battery life? | Supported by ESCI smartwatch queries and feature-based wearable shopping. |
| P08 | Mattress | What are the best mattresses for side sleepers with back pain? | Supported by ESCI mattress queries and high-consideration purchase behavior. |
| P09 | Skincare products | What are the best skincare products for acne-prone sensitive skin? | Supported by ESCI skincare queries and feature/ingredient-based shopping. |
| P10 | Robot vacuum | What are the best robot vacuums for pet hair and hardwood floors? | Supported by ESCI robot vacuum queries and suitability for feature-based household product comparison. |

---

## API Collection

For the API collection stage, I used DeepSeek’s API to retrieve AI responses for each of the 10 standardized prompts. Each prompt was queried 10 times. Each response was saved as a separate JSON file, giving:

```text
10 prompts × 10 runs = 100 JSON files
```

Each JSON file contains:

- prompt ID;
- product category;
- run ID;
- timestamp;
- model name;
- original prompt;
- response text;
- raw API response.

This file-level structure makes the collection reproducible and auditable.

---

## Statistics

For each saved JSON response, I computed three file-level statistics:

1. word count;
2. number of brands mentioned;
3. number of product features mentioned.

Word count is included as a basic response-length measure. It is useful as a sanity check and as context for interpreting brand and feature counts. Longer responses naturally have more opportunities to mention brands and product features.

Brand and feature counts were computed using dictionary-based matching. This is simple and reproducible. It may undercount brands or features that are not in the dictionaries, but it keeps the method transparent.

The final output includes:

- 100 JSON response files;
- a file-level statistics CSV;
- a prompt-level summary CSV;
- a total summary JSON.

---

## Limitations

This method has several limitations.

First, the final prompts are not exact verbatim top prompts from ChatGPT, Google AI Mode, or Claude. They are representative prompt types operationalized into standardized prompts.

Second, Amazon ESCI and Google Trends are shopping-search proxies, not private AI assistant prompt logs.

Third, Google AI Mode documentation describes product capabilities, not user-level prompt frequency.

Fourth, Profound, Semrush, and Similarweb are commercial sources. They are useful for structure and validation, but they do not replace open prompt-level data.

Fifth, the brand and feature statistics are dictionary-based. They are transparent but not exhaustive.

Given these constraints, the final list should be interpreted as ten representative, high-intent shopping-related AI prompt types suitable for API-based repeated collection and response auditing.

---

## References

- Google. “Shopping on Google: AI Mode and virtual try-on updates.”  
  https://blog.google/products-and-platforms/products/shopping/google-shopping-ai-mode-virtual-try-on-update/

- Google / Think with Google. “AI transforms shopping in Search.”  
  https://business.google.com/en-all/think/search-and-video/google-shopping-ai-mode-virtual-try-on-update/

- OpenAI. “How people are using ChatGPT.”  
  https://openai.com/index/how-people-are-using-chatgpt/

- Chatterji et al. “How People Use ChatGPT.” NBER Working Paper 34255.  
  https://www.nber.org/papers/w34255

- Amazon Science. “Shopping Queries Dataset: A Large-Scale ESCI Benchmark.”  
  https://github.com/amazon-science/esci-data

- Semrush. “How AI Tools Influence the Modern Buyer Journey.”  
  https://www.semrush.com/blog/ai-tools-the-modern-buyer-journey-study/

- Similarweb. “The AI Consumer Journey.”  
  https://www.similarweb.com/blog/marketing/geo/ai-consumer-journey/

- Profound. “We tracked 2 Million ChatGPT prompts. Shopping showed up less than 10% of the time.”  
  https://www.tryprofound.com/blog/chatgpt-shopping-analysis
