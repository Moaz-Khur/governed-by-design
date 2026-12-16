<script setup lang="ts">
interface GlossaryEntry {
  term: string
  definition: string
  category: 'regulatory' | 'technical' | 'banking' | 'acronym'
}

const glossary: GlossaryEntry[] = [
  // Regulatory
  { term: 'SS1/23', definition: 'PRA Supervisory Statement 1/23, Model risk management principles for banks. Published May 2023, effective 17 May 2024. Applies to models of all kinds, including AI and machine learning.', category: 'regulatory' },
  { term: 'PS21/3', definition: 'PRA Policy Statement on operational resilience (March 2021), with SS1/21. Requires firms to identify important business services, set impact tolerances for them and be able to remain within those tolerances.', category: 'regulatory' },
  { term: 'SS2/21', definition: 'PRA Supervisory Statement 2/21, Outsourcing and third party risk management.', category: 'regulatory' },
  { term: 'Consumer Duty', definition: 'FCA Principle 12 and PRIN 2A: firms must act to deliver good outcomes for retail customers. In force from 31 July 2023 for open products and services, and from 31 July 2024 for closed products.', category: 'regulatory' },
  { term: 'SM&CR', definition: 'Senior Managers and Certification Regime: the FCA and PRA framework for individual accountability in financial services firms.', category: 'regulatory' },
  { term: 'UK GDPR', definition: 'The UK version of the General Data Protection Regulation. With the Data Protection Act 2018, it governs the processing of personal data in the UK.', category: 'regulatory' },

  // Regulatory Bodies
  { term: 'FCA', definition: 'Financial Conduct Authority: the UK\'s conduct regulator for financial services firms.', category: 'acronym' },
  { term: 'PRA', definition: 'Prudential Regulation Authority: the UK\'s prudential regulator for banks, building societies, credit unions, insurers and major investment firms.', category: 'acronym' },
  { term: 'ICO', definition: 'Information Commissioner\'s Office: the UK\'s independent authority for data protection.', category: 'acronym' },

  // Technical
  { term: 'LLM', definition: 'Large Language Model: AI systems trained on vast text data to understand and generate human-like language.', category: 'technical' },
  { term: 'RAG', definition: 'Retrieval Augmented Generation: technique that enhances LLM responses by retrieving relevant information from a knowledge base.', category: 'technical' },
  { term: 'MCP', definition: 'Model Context Protocol: an open protocol for connecting AI models and agents to external tools and data sources.', category: 'technical' },
  { term: 'A2A', definition: 'Agent-to-agent: communication between AI agents working together. Also the name of an open protocol (Agent2Agent) for it.', category: 'technical' },
  { term: 'Kill Switch', definition: 'Emergency mechanism to immediately halt AI agent operations when unsafe behaviour is detected.', category: 'technical' },
  { term: 'Circuit Breaker', definition: 'Design pattern that prevents cascading failures by temporarily stopping calls to a failing service.', category: 'technical' },
  { term: 'Prompt Injection', definition: 'Attack technique where malicious input manipulates an LLM to ignore its instructions or perform unintended actions.', category: 'technical' },
  { term: 'Jailbreak', definition: 'Technique to bypass an LLM\'s safety guardrails and constraints.', category: 'technical' },
  { term: 'Defence in Depth', definition: 'Security strategy using multiple layers of controls so that if one fails, others continue to provide protection.', category: 'technical' },
  { term: 'OPA', definition: 'Open Policy Agent: policy engine for cloud-native environments that enables policy-as-code.', category: 'technical' },

  // Banking
  { term: 'KYC', definition: 'Know Your Customer: regulatory requirement to verify the identity of customers.', category: 'banking' },
  { term: 'AML', definition: 'Anti-money laundering: regulations and procedures to prevent criminals from disguising illegally obtained funds.', category: 'banking' },
  { term: 'PEP', definition: 'Politically Exposed Person: individual who holds or has held a prominent public position.', category: 'banking' },
  { term: 'PII', definition: 'Personally identifiable information: data that could identify a specific individual. UK data protection law uses the broader term personal data.', category: 'banking' },

  // Operations
  { term: 'SRE', definition: 'Site Reliability Engineering: discipline that applies software engineering to operations problems.', category: 'technical' },
  { term: 'SLO', definition: 'Service Level Objective: target value or range for a service level measured by an SLI.', category: 'technical' },
  { term: 'MTTR', definition: 'Mean Time To Recovery: average time to restore service after an incident.', category: 'technical' },
  { term: 'RTO', definition: 'Recovery Time Objective: maximum acceptable time to restore service after disruption.', category: 'technical' },
  { term: 'RPO', definition: 'Recovery Point Objective: maximum acceptable data loss measured in time.', category: 'technical' },
]

const categories = {
  regulatory: { label: 'Regulatory', color: 'orange' },
  technical: { label: 'Technical', color: 'blue' },
  banking: { label: 'Banking', color: 'green' },
  acronym: { label: 'Acronyms', color: 'purple' },
}

const searchQuery = ref('')
const selectedCategory = ref<string | null>(null)

const filteredGlossary = computed(() => {
  let items = [...glossary]

  if (selectedCategory.value) {
    items = items.filter(item => item.category === selectedCategory.value)
  }

  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    items = items.filter(
      item =>
        item.term.toLowerCase().includes(query) ||
        item.definition.toLowerCase().includes(query)
    )
  }

  return items.sort((a, b) => a.term.localeCompare(b.term))
})

const groupedGlossary = computed(() => {
  const groups: Record<string, GlossaryEntry[]> = {}
  for (const item of filteredGlossary.value) {
    const letter = item.term[0].toUpperCase()
    if (!groups[letter]) {
      groups[letter] = []
    }
    groups[letter].push(item)
  }
  return groups
})

useHead({
  title: 'Glossary | Governed by Design',
})
</script>

<template>
  <div class="min-h-screen">
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <!-- Header -->
      <div class="text-center mb-10">
        <h1 class="text-4xl font-semibold mb-4">Glossary</h1>
        <p class="text-gray-600">
          Key terms, acronyms and regulatory references used in the series.
        </p>
      </div>

      <!-- Filters -->
      <div class="flex flex-col sm:flex-row gap-4 mb-8">
        <div class="flex-1">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search terms..."
            class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-gold focus:border-gold outline-none"
          />
        </div>
        <div class="flex gap-2">
          <button
            v-for="(cat, key) in categories"
            :key="key"
            :class="[
              'px-3 py-2 text-sm font-medium rounded-lg transition-colors',
              selectedCategory === key
                ? 'bg-ink text-white'
                : 'bg-white border border-gray-300 text-gray-700 hover:bg-gray-50',
            ]"
            @click="selectedCategory = selectedCategory === key ? null : key"
          >
            {{ cat.label }}
          </button>
        </div>
      </div>

      <!-- Glossary List -->
      <div v-if="Object.keys(groupedGlossary).length > 0" class="space-y-8">
        <div v-for="(items, letter) in groupedGlossary" :key="letter">
          <h2 class="text-2xl mb-4 border-b border-gold/40 pb-2">
            {{ letter }}
          </h2>
          <dl class="space-y-4">
            <div
              v-for="item in items"
              :key="item.term"
              class="bg-white rounded-lg border border-gray-200 p-4"
            >
              <dt class="flex items-center gap-2 mb-2">
                <span class="font-semibold text-gray-900">{{ item.term }}</span>
                <span
                  :class="[
                    'text-xs px-2 py-0.5 rounded-full',
                    {
                      'bg-gold-100 text-gold-800': item.category === 'regulatory',
                      'bg-ink-100 text-ink-800': item.category === 'technical',
                      'bg-emerald-50 text-emerald-800': item.category === 'banking',
                      'bg-gray-100 text-gray-700': item.category === 'acronym',
                    },
                  ]"
                >
                  {{ categories[item.category].label }}
                </span>
              </dt>
              <dd class="text-gray-600">{{ item.definition }}</dd>
            </div>
          </dl>
        </div>
      </div>

      <div v-else class="text-center py-12 text-gray-500">
        <p>No terms found matching your search.</p>
      </div>
    </div>
  </div>
</template>
