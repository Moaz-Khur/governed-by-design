// Architecture & Strategy: quizzes and exercises

import type { QuizQuestion, Exercise } from './governance'

export const architectureQuizzes: QuizQuestion[] = [
  // Chapter 1: Business Case
  {
    id: 'arc-1-q1',
    type: 'scenario',
    question: 'Your bank is prioritising AI agent use cases. Which should you start with?',
    options: [
      'Credit decisioning - highest potential value',
      'Account balance queries - low risk, high volume',
      'Investment advice - biggest customer impact',
      'Fraud detection - critical for security'
    ],
    correctAnswer: 1,
    explanation: 'The book recommends starting with low-risk, high-volume use cases such as balance queries. They build platform maturity and governance patterns before higher-risk uses such as credit decisioning or advice, which bring extra regulatory requirements.',
    difficulty: 'intermediate',
    chapter: 1,
    tags: ['prioritisation', 'use-cases', 'strategy']
  },

  // Chapter 4: System Architecture
  {
    id: 'arc-4-q1',
    type: 'multiple-choice',
    question: 'In the reference architecture, where should policy enforcement occur?',
    options: [
      'In the LLM system prompt only',
      'In a dedicated policy layer before and after LLM calls',
      'In the client application',
      'At the API gateway'
    ],
    correctAnswer: 1,
    explanation: 'Policy enforcement should be in a dedicated layer that evaluates policies deterministically, separate from the LLM. Policies are checked both before (can this action proceed?) and after (is this response appropriate?) LLM calls.',
    difficulty: 'intermediate',
    chapter: 4,
    tags: ['architecture', 'policy', 'design']
  },
  {
    id: 'arc-4-q2',
    type: 'true-false',
    question: 'The LLM should make final decisions about whether transactions are permitted.',
    correctAnswer: false,
    explanation: 'LLMs should never make authoritative policy decisions. Policy enforcement must be deterministic code that evaluates rules consistently. The LLM can suggest actions, but a separate policy engine must approve or deny them.',
    difficulty: 'beginner',
    chapter: 4,
    tags: ['architecture', 'policy', 'llm']
  },

  // Chapter 5: Policy Enforcement Architecture
  {
    id: 'arc-5-q1',
    type: 'multiple-choice',
    question: 'Which approach to policy-as-code does the book recommend for AI agent platforms?',
    options: [
      'Hard-code policies in the application',
      'Store policies in a database table',
      'Use a policy engine like Open Policy Agent (OPA) with Rego policies',
      'Embed policies in the LLM system prompt'
    ],
    correctAnswer: 2,
    explanation: 'Policy engines like OPA with Rego provide declarative, version-controlled, testable policies separate from application code. This enables policy changes without code deployments and maintains clear audit trails.',
    difficulty: 'intermediate',
    chapter: 5,
    tags: ['policy', 'opa', 'rego']
  },

  // Chapter 6: Hybrid Java/Python Architecture
  {
    id: 'arc-6-q1',
    type: 'multiple-choice',
    question: 'Why does the reference architecture use both Java and Python?',
    options: [
      'To use different languages for different teams',
      'Java for enterprise integration, Python for AI/ML ecosystem',
      'To reduce licensing costs',
      'Python is faster for all operations'
    ],
    correctAnswer: 1,
    explanation: 'Java excels at enterprise integration (banking APIs, transaction management, security). Python dominates the AI/ML ecosystem (LangChain, ML libraries, LLM integrations). Using both leverages each ecosystem\'s strengths.',
    difficulty: 'beginner',
    chapter: 6,
    tags: ['architecture', 'java', 'python']
  },

  // Chapter 8: Resilience and Kill Switch
  {
    id: 'arc-8-q1',
    type: 'multiple-choice',
    question: 'What should a kill switch do when activated?',
    options: [
      'Slowly wind down agent operations over 24 hours',
      'Immediately halt all AI agent operations and route to fallback',
      'Send an alert to the operations team',
      'Reduce agent capabilities by 50%'
    ],
    correctAnswer: 1,
    explanation: 'A kill switch must immediately halt operations—this is a safety mechanism for emergencies. Graceful degradation is for planned scenarios; kill switches are for "stop everything now" situations. Fallback paths (e.g., human agents) must be ready.',
    difficulty: 'beginner',
    chapter: 8,
    tags: ['resilience', 'kill-switch', 'safety']
  },
  {
    id: 'arc-8-q2',
    type: 'scenario',
    question: 'Your AI agent platform experiences a spike in hallucinated responses. What architectural pattern should activate?',
    options: [
      'Auto-scaling to handle increased load',
      'Circuit breaker to stop calls to the failing LLM',
      'Retry logic with exponential backoff',
      'Load balancing across multiple instances'
    ],
    correctAnswer: 1,
    explanation: 'In the book\'s design, a circuit breaker can open on quality signals as well as errors, stopping further calls to the problematic model while traffic fails over to an alternative or to human agents. Scaling, retries and load balancing do nothing about bad answers.',
    difficulty: 'intermediate',
    chapter: 8,
    tags: ['resilience', 'circuit-breaker', 'patterns']
  },

  // Chapter 11: Observability Architecture
  {
    id: 'arc-11-q1',
    type: 'multiple-choice',
    question: 'What is the primary purpose of structured logging in AI agent platforms?',
    options: [
      'To reduce log storage costs',
      'To enable queryable, aggregatable audit trails for compliance',
      'To make logs readable by developers',
      'To comply with GDPR'
    ],
    correctAnswer: 1,
    explanation: 'Structured logging (JSON format with consistent fields) enables sophisticated querying, aggregation, and correlation. For regulated environments, this supports audit requirements by making it easy to reconstruct what happened and why.',
    difficulty: 'intermediate',
    chapter: 11,
    tags: ['observability', 'logging', 'audit']
  },

]

export const architectureExercises: Exercise[] = [
  {
    id: 'arc-ex1',
    type: 'matching',
    title: 'Architecture Pattern Matching',
    description: 'Match each scenario to the most appropriate architectural pattern.',
    chapter: 4,
    content: {
      scenarios: [
        'LLM provider is experiencing intermittent failures',
        'Need to prevent AI agent from exceeding daily spending limits',
        'Want to test new prompts without affecting production',
        'Must ensure all requests can be traced end-to-end',
        'Need to switch between LLM providers without code changes'
      ],
      patterns: [
        'Circuit Breaker',
        'Policy Enforcement Layer',
        'Feature Flags / A-B Testing',
        'Distributed Tracing with Correlation IDs',
        'Provider Abstraction Layer'
      ],
      correctMatches: [0, 1, 2, 3, 4]
    },
    tags: ['architecture', 'patterns', 'design']
  },
  {
    id: 'arc-ex2',
    type: 'case-study',
    title: 'Architecture Decision: Multi-Provider Strategy',
    description: 'Evaluate the trade-offs of different LLM provider strategies.',
    chapter: 8,
    content: {
      scenario: `Your bank is designing its AI agent platform. You need to decide on an LLM provider strategy. Consider:

- Primary provider: a single commercial LLM API
- Estimated volume: 1 million interactions/month
- Resilience requirement: the service must stay within its impact tolerance if the primary provider fails, and the bank needs a credible exit plan for the provider
- Budget: Optimise for cost while meeting reliability requirements`,
      options: [
        {
          name: 'Single Provider',
          pros: ['Simpler architecture', 'Lower development cost', 'Consistent behaviour'],
          cons: ['Single point of failure', 'Vendor lock-in', 'No pricing leverage']
        },
        {
          name: 'Active-Passive Multi-Provider',
          pros: ['Failover capability', 'Supports exit planning for a material third party', 'Some vendor leverage'],
          cons: ['Passive provider may have cold-start issues', 'Still primarily dependent on one provider', 'Testing complexity']
        },
        {
          name: 'Active-Active Multi-Provider',
          pros: ['No single point of failure', 'Can route by cost/capability', 'Maximum leverage'],
          cons: ['Highest complexity', 'Behaviour differences between providers', 'Testing and prompt management overhead']
        }
      ],
      questions: [
        'Which strategy would you recommend for this scenario?',
        'How would you handle the different capabilities of each provider?',
        'What abstraction layer would you design?',
        'How would you test failover?'
      ]
    },
    tags: ['architecture', 'providers', 'resilience']
  },
  {
    id: 'arc-ex3',
    type: 'checklist',
    title: 'Architecture Review Checklist',
    description: 'Use this checklist when reviewing AI agent platform architecture designs.',
    chapter: 18,
    content: {
      sections: [
        {
          title: 'Governance Integration',
          items: [
            'Policy enforcement is a separate, deterministic layer',
            'All decisions are logged with full context',
            'Kill switch can halt operations within defined RTO',
            'Human escalation paths are architected in'
          ]
        },
        {
          title: 'Resilience',
          items: [
            'Circuit breakers protect against cascade failures',
            'Fallback paths exist for all critical functions',
            'Provider abstraction enables switching without code changes',
            'Graceful degradation is designed, not accidental'
          ]
        },
        {
          title: 'Security',
          items: [
            'Input sanitisation occurs before LLM processing',
            'Output filtering catches sensitive data leakage',
            'Secrets are managed through dedicated secret management',
            'Network segmentation isolates AI components'
          ]
        },
        {
          title: 'Observability',
          items: [
            'Structured logging with correlation IDs',
            'Metrics cover business outcomes, not just technical health',
            'Traces span the full request lifecycle',
            'Dashboards support both operations and audit'
          ]
        },
        {
          title: 'Cost Management',
          items: [
            'Token usage is tracked and attributed',
            'Cost alerts are configured',
            'Caching strategy reduces redundant LLM calls',
            'Model selection is cost-aware'
          ]
        }
      ]
    },
    tags: ['architecture', 'review', 'checklist']
  }
]

export default {
  quizzes: architectureQuizzes,
  exercises: architectureExercises
}
