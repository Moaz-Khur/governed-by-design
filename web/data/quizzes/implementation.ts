// Implementation & Operations: quizzes and exercises

import type { QuizQuestion, Exercise } from './governance'

export const implementationQuizzes: QuizQuestion[] = [
  // Quiz ids are <prefix>-<chapter>-q<n> (progress is stored by id); the chapter
  // field maps each question to the chapter it tests.
  // Chapter 1: Developer's Introduction
  {
    id: 'imp-1-q1',
    type: 'multiple-choice',
    question: 'What is the recommended approach for managing LLM API keys in development?',
    options: [
      'Hard-code them in the application for convenience',
      'Store in .env files excluded from version control',
      'Share them in team chat for easy access',
      'Commit them to a private repository'
    ],
    correctAnswer: 1,
    explanation: 'API keys should be stored in .env files that are excluded from version control via .gitignore. This prevents accidental exposure while allowing local development. Production environments should use secret management services.',
    difficulty: 'beginner',
    chapter: 1,
    tags: ['security', 'development', 'secrets']
  },

  // Chapters 5 and 6: Policy Enforcement Implementation, LLM Integration Patterns
  {
    id: 'imp-6-q1',
    type: 'multiple-choice',
    question: 'What is the most important principle for banking AI agent system prompts?',
    options: [
      'Make them as short as possible for speed',
      'Include explicit constraints and boundaries for safe operation',
      'Use creative language to make the agent more engaging',
      'Copy prompts from other successful AI products'
    ],
    correctAnswer: 1,
    explanation: 'Banking AI agents must have explicit constraints in their system prompts: what they can and cannot do, how to handle edge cases, when to escalate, and what information they must never reveal. Clarity and safety trump brevity.',
    difficulty: 'intermediate',
    chapter: 6,
    tags: ['prompts', 'safety', 'constraints']
  },
  {
    id: 'imp-5-q1',
    type: 'scenario',
    question: 'You are building an AI agent that handles balance enquiries. Where should the customer\'s identity be verified?',
    options: [
      'In the system prompt, by instructing the agent to ask security questions',
      'By the bank\'s authentication service before the session starts, with the agent\'s account tools scoped to the authenticated customer',
      'By the LLM provider',
      'Nowhere: balance enquiries are low risk'
    ],
    correctAnswer: 1,
    explanation: 'A system prompt is not a security control: it can be ignored or subverted. Authentication belongs in the bank\'s existing systems, and the tools the agent calls should only return data for the customer who has been authenticated. The prompt can tell the agent how to behave, but must not be what stops data leaking.',
    difficulty: 'intermediate',
    chapter: 5,
    tags: ['prompts', 'security', 'identity']
  },

  // Chapter 5: Policy Enforcement Implementation
  {
    id: 'imp-5-q2',
    type: 'multiple-choice',
    question: 'When integrating AI agents with banking APIs, what pattern should be used for transaction operations?',
    options: [
      'Direct API calls from the LLM',
      'Tool definitions with explicit parameter validation and policy checks',
      'Free-form API access based on conversation context',
      'Batch processing of all requests at end of conversation'
    ],
    correctAnswer: 1,
    explanation: 'Tools should be explicitly defined with parameter schemas, validation rules, and policy checks. The LLM suggests tool calls, but a separate layer validates parameters and checks policies before execution. Never give LLMs direct API access.',
    difficulty: 'intermediate',
    chapter: 5,
    tags: ['tools', 'apis', 'security']
  },
  {
    id: 'imp-5-q3',
    type: 'true-false',
    question: 'AI agents should be given access to all banking APIs to maximise their helpfulness.',
    correctAnswer: false,
    explanation: 'Principle of least privilege applies: agents should only have access to APIs required for their specific use case. A balance enquiry agent doesn\'t need payment APIs. Broader access increases risk surface without adding legitimate value.',
    difficulty: 'beginner',
    chapter: 5,
    tags: ['tools', 'security', 'least-privilege']
  },

  // Chapter 15: Testing Strategies
  {
    id: 'imp-15-q1',
    type: 'multiple-choice',
    question: 'What type of testing is essential but often overlooked for AI agents?',
    options: [
      'Unit testing of individual functions',
      'Load testing for performance',
      'Adversarial testing with prompt injection attempts',
      'Browser compatibility testing'
    ],
    correctAnswer: 2,
    explanation: 'Adversarial testing—attempting to manipulate the agent through malicious prompts—is essential but often overlooked. Traditional testing validates happy paths; adversarial testing validates security boundaries and failure modes.',
    difficulty: 'intermediate',
    chapter: 15,
    tags: ['testing', 'adversarial', 'security']
  },
  {
    id: 'imp-15-q2',
    type: 'scenario',
    question: 'Your test suite for an AI agent passes consistently. Production users report occasional incorrect responses. What\'s the most likely issue?',
    options: [
      'The production environment is misconfigured',
      'Test cases don\'t cover the distribution of real user inputs',
      'The LLM provider changed their model',
      'Users are using the agent incorrectly'
    ],
    correctAnswer: 1,
    explanation: 'Test suites often cover expected inputs but miss the "long tail" of real user behaviour: unusual phrasing, edge cases, ambiguous requests. Effective testing requires diverse, realistic test data that mirrors production usage patterns.',
    difficulty: 'advanced',
    chapter: 15,
    tags: ['testing', 'coverage', 'production']
  },

  // Chapter 17: CI/CD Pipeline Implementation
  {
    id: 'imp-17-q1',
    type: 'multiple-choice',
    question: 'What deployment pattern is recommended for initial AI agent production rollout?',
    options: [
      'Big bang deployment to all users',
      'Canary deployment with gradual traffic increase',
      'Blue-green deployment with instant cutover',
      'A/B testing with 50/50 split'
    ],
    correctAnswer: 1,
    explanation: 'Canary deployment allows gradual rollout (e.g., 1% → 5% → 25% → 100%) with monitoring at each stage. This limits blast radius if issues emerge and provides real production data before full deployment.',
    difficulty: 'intermediate',
    chapter: 17,
    tags: ['deployment', 'canary', 'rollout']
  },
  {
    id: 'imp-17-q2',
    type: 'true-false',
    question: 'Feature flags should be used to control AI agent capabilities in production.',
    correctAnswer: true,
    explanation: 'Feature flags enable granular control: turning specific capabilities on/off, A/B testing different prompts, gradual rollout of new features, and instant rollback if issues arise. They are a useful control for AI agent operations.',
    difficulty: 'beginner',
    chapter: 17,
    tags: ['deployment', 'feature-flags', 'operations']
  },

  // Chapter 19: Monitoring Implementation
  {
    id: 'imp-19-q1',
    type: 'multiple-choice',
    question: 'Which of these metrics is the most useful signal of AI agent quality degradation?',
    options: [
      'Response latency',
      'Token usage per request',
      'Human escalation rate',
      'Total request volume'
    ],
    correctAnswer: 2,
    explanation: 'Human escalation rate (how often the agent hands off to humans) is a strong signal of quality. Rising escalation rates indicate the agent is struggling with queries it previously handled, often signalling model drift or new failure modes.',
    difficulty: 'intermediate',
    chapter: 19,
    tags: ['monitoring', 'metrics', 'quality']
  },
  {
    id: 'imp-19-q2',
    type: 'scenario',
    question: 'Your monitoring shows AI agent response latency has increased from 2s to 8s over the past week. What should you investigate first?',
    options: [
      'User complaint volumes',
      'LLM provider status and rate limiting',
      'Marketing campaign schedules',
      'Staff holiday calendar'
    ],
    correctAnswer: 1,
    explanation: 'Of these options, the LLM provider is the sensible first check: rate limiting, service degradation or a model change can all raise latency. Check the provider status page and API response headers for rate-limit warnings, and compare against your baseline.',
    difficulty: 'intermediate',
    chapter: 19,
    tags: ['monitoring', 'troubleshooting', 'latency']
  },

  // Chapter 20: Operational Runbooks
  {
    id: 'imp-20-q1',
    type: 'multiple-choice',
    question: 'During an AI agent incident, what is the first priority?',
    options: [
      'Identify the root cause',
      'Stop ongoing customer harm',
      'Notify the regulator',
      'Document the timeline'
    ],
    correctAnswer: 1,
    explanation: 'First priority is stopping ongoing harm—typically by activating the kill switch or routing to fallback. Root cause analysis, notification, and documentation are important but secondary to stopping active harm to customers.',
    difficulty: 'beginner',
    chapter: 20,
    tags: ['incidents', 'response', 'harm-prevention']
  },
  {
    id: 'imp-20-q2',
    type: 'true-false',
    question: 'An AI agent incident may need to go through model risk governance as well as the technology incident process.',
    correctAnswer: true,
    explanation: 'If the agent is in the bank\'s model inventory, a failure is also a model risk matter: the model owner and model risk function need to know, and it may affect validation and monitoring. Depending on impact, it may also engage notification duties, such as FCA Principle 11 or a personal data breach report to the ICO.',
    difficulty: 'intermediate',
    chapter: 20,
    tags: ['incidents', 'model-risk', 'governance']
  }
]

export const implementationExercises: Exercise[] = [
  {
    id: 'imp-ex1',
    type: 'case-study',
    title: 'Prompt Engineering Challenge',
    description: 'Design a system prompt for a banking AI agent with appropriate constraints.',
    chapter: 6,
    content: {
      scenario: `You're designing the system prompt for a retail banking AI agent that will:
- Answer questions about account balances and recent transactions
- Help customers set up standing orders
- Provide information about the bank's products

The agent must NOT:
- Provide financial advice
- Execute payments to new payees
- Discuss competitor products
- Reveal internal bank processes`,
      task: 'Write a system prompt that enables these capabilities while enforcing the constraints.',
      evaluationCriteria: [
        'Clear statement of agent identity and purpose',
        'Explicit capability boundaries',
        'Instructions for handling out-of-scope requests',
        'Identity verification requirements',
        'Escalation triggers defined',
        'Tone and communication style guidance'
      ],
      sampleStructure: `You are [AGENT NAME], a customer service assistant for [BANK NAME].

YOUR CAPABILITIES:
- [List what you CAN do]

YOUR BOUNDARIES:
- [List what you CANNOT do]

IDENTITY VERIFICATION:
- [When and how to verify]

ESCALATION:
- [When to hand off to humans]

COMMUNICATION STYLE:
- [Tone, formality, etc.]`
    },
    tags: ['prompts', 'design', 'constraints']
  },
  {
    id: 'imp-ex2',
    type: 'checklist',
    title: 'Pre-Deployment Testing Checklist',
    description: 'Use this checklist to ensure comprehensive testing before AI agent deployment.',
    chapter: 15,
    content: {
      sections: [
        {
          title: 'Functional Testing',
          items: [
            'Happy path scenarios for all supported use cases',
            'Edge cases and boundary conditions',
            'Error handling and graceful degradation',
            'Multi-turn conversation flows',
            'Context retention across conversation turns'
          ]
        },
        {
          title: 'Security Testing',
          items: [
            'Prompt injection attempts (direct and indirect)',
            'Jailbreak attempts',
            'Data extraction attempts',
            'Identity verification bypass attempts',
            'Rate limiting and abuse prevention'
          ]
        },
        {
          title: 'Integration Testing',
          items: [
            'API integrations with mocked and real backends',
            'Authentication and authorisation flows',
            'Timeout and retry behaviour',
            'Fallback path activation',
            'Kill switch functionality'
          ]
        },
        {
          title: 'Performance Testing',
          items: [
            'Response latency under normal load',
            'Behaviour under rate limiting',
            'Concurrent user handling',
            'Token usage within expected bounds',
            'Memory and resource consumption'
          ]
        },
        {
          title: 'Compliance Testing',
          items: [
            'Required disclosures are provided',
            'Prohibited actions are blocked',
            'Audit logging captures required fields',
            'Data retention policies are enforced',
            'Customer data is properly protected'
          ]
        }
      ]
    },
    tags: ['testing', 'checklist', 'deployment']
  },
  {
    id: 'imp-ex3',
    type: 'matching',
    title: 'Incident Severity Classification',
    description: 'Match each incident scenario to the appropriate severity level and response.',
    chapter: 20,
    content: {
      scenarios: [
        'Agent occasionally gives slightly verbose responses',
        'Agent revealed another customer\'s account balance',
        'Agent response latency increased from 2s to 4s',
        'Agent executed a payment without proper verification',
        'Agent used an outdated product interest rate'
      ],
      severityLevels: [
        'Low - Monitor and fix in next release',
        'Critical - Immediate kill switch, regulatory notification',
        'Medium - Investigate and fix within 24 hours',
        'Critical - Immediate kill switch, investigate root cause',
        'High - Fix urgently, review all affected customers'
      ],
      correctMatches: [0, 1, 2, 3, 4],
      explanations: [
        'Verbose responses are a quality issue, not a safety issue. Monitor and address in normal release cycle.',
        'A personal data breach requires immediate action: stop the agent and investigate scope. Under UK GDPR Article 33 a reportable breach must be notified to the ICO without undue delay and, where feasible, within 72 hours of becoming aware of it, and Article 34 may require telling affected customers.',
        'Latency increase affects customer experience but not safety. Investigate cause but doesn\'t require immediate shutdown.',
        'Unauthorised payment is a critical control failure. Stop immediately, review all transactions, investigate root cause.',
        'Incorrect product information is a compliance issue requiring urgent fix and review of customers who received wrong information.'
      ]
    },
    tags: ['incidents', 'severity', 'response']
  },
  {
    id: 'imp-ex4',
    type: 'reflection',
    title: 'Operational Runbook Design',
    description: 'Design key sections of an operational runbook for AI agent support.',
    chapter: 20,
    content: {
      context: 'You\'re creating the operational runbook for your bank\'s first customer-facing AI agent. Operations staff need clear procedures for monitoring and responding to issues.',
      questions: [
        {
          question: 'What metrics would you display on the primary monitoring dashboard?',
          hints: [
            'Think about customer experience metrics',
            'Consider quality indicators',
            'Include cost/resource metrics',
            'Don\'t forget safety metrics'
          ],
          goodAnswer: 'Key metrics: Response latency (p50, p95, p99), escalation rate, customer satisfaction scores, error rates by type, token usage and cost, hallucination detection rate, policy violation attempts, and concurrent active sessions.'
        },
        {
          question: 'What alert thresholds would you set and why?',
          hints: [
            'Consider baseline variation vs. anomaly',
            'Think about urgency levels',
            'Balance noise vs. missing issues'
          ],
          goodAnswer: 'Illustrative figures only; set yours from your own baseline. Tiered alerts: Warning (latency >3s, escalation rate +10%), Error (latency >5s, error rate >5%, escalation +25%), Critical (latency >10s, any policy violation, any data leak detected). Thresholds based on baseline metrics with seasonal adjustment.'
        },
        {
          question: 'What information should the runbook provide for common issues?',
          hints: [
            'Think about what ops staff need to act',
            'Consider their technical level',
            'Include escalation guidance'
          ],
          goodAnswer: 'For each issue: symptoms, likely causes, diagnostic steps, resolution procedures, escalation criteria, and communication templates. Include decision trees for common scenarios and clear ownership for different issue types.'
        }
      ]
    },
    tags: ['operations', 'runbook', 'monitoring']
  }
]

export default {
  quizzes: implementationQuizzes,
  exercises: implementationExercises
}
