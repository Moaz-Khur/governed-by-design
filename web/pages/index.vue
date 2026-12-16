<script setup lang="ts">
import series from '~/data/series.json'

const uk = series.volumes.find(v => v.id === 'uk')!
const proposed = series.volumes.filter(v => v.status === 'proposed')

const audiences = [
  { book: BOOKS.governance, heading: 'Boards, risk and compliance', who: 'Board members, CROs, compliance officers, model-risk and audit staff' },
  { book: BOOKS.architecture, heading: 'Technology leadership', who: 'CTOs, CIOs, enterprise architects' },
  { book: BOOKS.implementation, heading: 'Engineering', who: 'Software, ML and platform engineers, SREs' },
]

const themes = [
  { title: 'UK regulation, cited', text: 'PRA and FCA expectations, UK GDPR and operational resilience, each tied back to the primary source.' },
  { title: 'Governance first', text: 'Policy enforcement, audit trails and human oversight designed in, not added later.' },
  { title: 'Defence in depth', text: 'Layered controls, so that one failure does not become an incident.' },
  { title: 'Checked in the open', text: 'Each chapter has a public verification ledger listing its sources and the claims a practitioner should check.' },
]

useHead({ title: 'Governed by Design | Esploro Group Press' })
</script>

<template>
  <div>
    <section class="bg-ink text-white">
      <div class="container-page py-20 md:py-24">
        <div class="max-w-3xl">
          <p class="eyebrow text-gold-300 mb-5">A series from Esploro Group Press</p>
          <h1 class="text-5xl md:text-6xl lg:text-7xl font-semibold text-white mb-5 text-balance">
            Governed by Design
          </h1>
          <div class="rule-gold mb-6" />
          <p class="text-xl md:text-2xl text-ink-100 mb-4 font-serif">
            Building AI agent platforms that meet financial regulation
          </p>
          <p class="text-ink-200 mb-8 max-w-2xl">
            The first volume covers UK banking in three books, from board-level governance to working code.
            It is a <strong class="text-gold-300 font-medium">draft</strong>: practitioners are checking each chapter
            against primary sources, and the text aims to state the law and guidance as at December 2026.
          </p>
          <div class="flex flex-wrap gap-3">
            <NuxtLink to="#books" class="btn-gold">Start reading</NuxtLink>
            <NuxtLink to="/contribute" class="btn border border-ink-300 text-white hover:bg-ink-600">Help verify a chapter</NuxtLink>
            <NuxtLink to="/search" class="btn text-ink-100 hover:text-white">Search</NuxtLink>
          </div>
        </div>
      </div>
    </section>

    <section class="py-16 bg-white border-b border-ink-100">
      <div class="container-page">
        <div class="text-center mb-10">
          <h2 class="text-3xl md:text-4xl mb-3">Where to start</h2>
          <p class="text-gray-600 max-w-2xl mx-auto">Each book stands on its own and cross-refers to the others.</p>
        </div>
        <div class="grid md:grid-cols-3 gap-6">
          <NuxtLink v-for="a in audiences" :key="a.book.id" :to="a.book.path" class="audience-card">
            <span class="font-sans font-semibold tracking-wider text-xl text-gold-600">{{ a.book.prefix }}</span>
            <h3 class="font-sans font-semibold text-ink-900 mt-2 mb-1">{{ a.heading }}</h3>
            <p class="text-sm text-gray-600 mb-4">{{ a.who }}</p>
            <span class="text-ink text-sm font-medium">Start with {{ a.book.title }} &rarr;</span>
          </NuxtLink>
        </div>
      </div>
    </section>

    <section id="books" class="py-16">
      <div class="container-page">
        <div class="flex flex-wrap items-end justify-between gap-4 mb-10">
          <div>
            <p class="eyebrow mb-2">Volume 1</p>
            <h2 class="text-3xl md:text-4xl">{{ uk.title }}</h2>
          </div>
          <StatusBadge :status="uk.status" kind="volume" />
        </div>

        <div class="space-y-5">
          <NuxtLink
            v-for="book in BOOK_LIST"
            :key="book.id"
            :to="book.path"
            class="block card p-6 md:p-8 transition-all hover:border-gold hover:shadow-md"
          >
            <div class="flex flex-col md:flex-row md:items-start gap-6">
              <div class="w-16 h-20 rounded-sm bg-ink flex items-center justify-center flex-shrink-0 border-b-4 border-gold">
                <span class="font-sans font-semibold tracking-wider text-lg text-gold-300">{{ book.prefix }}</span>
              </div>
              <div class="flex-1">
                <p class="text-sm text-gray-500 mb-1">{{ book.chapters }} chapters</p>
                <h3 class="text-2xl md:text-3xl mb-2">{{ book.title }}</h3>
                <p class="text-gray-700 mb-3">{{ book.summary }}</p>
                <p class="text-sm text-gray-500 mb-4"><strong>For:</strong> {{ book.audience }}</p>
                <div class="flex flex-wrap gap-2">
                  <span v-for="topic in book.topics" :key="topic" class="text-xs bg-ink-50 text-ink-600 px-2 py-1 rounded">{{ topic }}</span>
                </div>
              </div>
            </div>
          </NuxtLink>
        </div>
      </div>
    </section>

    <section class="py-16 bg-white border-y border-ink-100">
      <div class="container-page">
        <h2 class="text-3xl md:text-4xl text-center mb-10">What runs through the series</h2>
        <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-8">
          <div v-for="t in themes" :key="t.title">
            <div class="rule-gold mb-4" />
            <h3 class="font-sans font-semibold text-ink-900 mb-2">{{ t.title }}</h3>
            <p class="text-sm text-gray-600">{{ t.text }}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="py-16">
      <div class="container-page grid gap-8 md:grid-cols-2">
        <div class="card p-8">
          <p class="eyebrow mb-2">For practitioners</p>
          <h2 class="text-3xl mb-3">Check a chapter against the source</h2>
          <p class="text-gray-600 mb-6">
            Compliance officers, model-risk managers, lawyers, auditors and bank engineers can verify a chapter,
            report errors or contribute a case study. Every contributor is credited in the book, by name or anonymously.
          </p>
          <NuxtLink to="/contribute" class="btn-primary">How to contribute</NuxtLink>
        </div>
        <div class="card p-8">
          <p class="eyebrow mb-2">More jurisdictions</p>
          <h2 class="text-3xl mb-3">{{ proposed.length }} volumes proposed</h2>
          <p class="text-gray-600 mb-6">
            {{ proposed.map(v => v.jurisdiction).join(', ') }}. Each needs a jurisdiction editor and practitioners who know the local rules.
          </p>
          <NuxtLink to="/series" class="btn-outline">See the series</NuxtLink>
        </div>
      </div>
    </section>
  </div>
</template>
