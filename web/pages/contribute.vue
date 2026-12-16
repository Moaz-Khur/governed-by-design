<script setup lang="ts">
const forms = [
  {
    form: 'chapter-verification' as const,
    title: 'Verify a chapter',
    text: 'Check a chapter\'s claims against the primary sources listed in its ledger and record what you found.',
  },
  {
    form: 'errata' as const,
    title: 'Report an error',
    text: 'A wrong reference, an out-of-date rule, a broken example or an unclear passage. One issue per error.',
  },
  {
    form: 'practitioner-review' as const,
    title: 'Practitioner review',
    text: 'Read a chapter as someone who does this work, and say whether it matches how things are done in practice.',
  },
  {
    form: 'case-study' as const,
    title: 'Propose a case study',
    text: 'An anonymised scenario or lesson from your own work that would help other readers. Nothing confidential.',
  },
  {
    form: 'jurisdiction-editor' as const,
    title: 'Become a jurisdiction editor',
    text: 'Lead a volume for your jurisdiction: agree the outline, recruit reviewers and sign off chapters.',
  },
]

const roles = [
  { id: 'verifier', name: 'Verifier', text: 'Checks the specific claims in a chapter\'s ledger against the primary sources, and records the result.' },
  { id: 'practitioner-reviewer', name: 'Practitioner reviewer', text: 'Compliance, model risk, legal, risk or audit professional who reviews a chapter for accuracy and realism.' },
  { id: 'technical-reviewer', name: 'Technical reviewer', text: 'Engineer or architect who reviews the design patterns and code in <em>Architecture &amp; Strategy</em> and <em>Implementation &amp; Operations</em>.' },
  { id: 'jurisdiction-editor', name: 'Jurisdiction editor', text: 'Owns one jurisdiction volume, from proposal to publication.' },
  { id: 'errata', name: 'Errata', text: 'Reports or fixes individual errors.' },
  { id: 'code', name: 'Code', text: 'Contributes to the example code, the build scripts or this web reader.' },
  { id: 'author', name: 'Author', text: 'Writes new chapters or substantial new sections.' },
  { id: 'illustration', name: 'Illustration', text: 'Draws diagrams and figures.' },
  { id: 'translation', name: 'Translation', text: 'Translates a volume or book.' },
]

const statuses = ['unverified', 'in-review', 'verified', 'needs-update']

useHead({ title: 'Contribute | Governed by Design' })
</script>

<template>
  <div>
    <section class="bg-ink text-white py-14">
      <div class="container-page">
        <p class="eyebrow text-gold-300 mb-3">For practitioners</p>
        <h1 class="text-4xl md:text-5xl font-semibold text-white mb-4">Contribute</h1>
        <p class="text-ink-100 max-w-2xl">
          The series is written in the open and checked by the people who work under the rules it describes:
          compliance officers, model-risk managers, lawyers, risk and audit staff, and bank engineers.
          You do not need to know Git to take part. Every route below starts with a GitHub issue form.
        </p>
      </div>
    </section>

    <section class="py-12">
      <div class="container-page grid gap-12 lg:grid-cols-3">
        <div class="lg:col-span-2 space-y-12">
          <section id="verification">
            <h2 class="text-3xl mb-1">What verification means</h2>
            <div class="rule-gold mb-4" />
            <div class="prose max-w-none">
              <p>
                Each chapter has a ledger file, <code>verification/uk/&lt;chapter&gt;.yml</code>, that lists the
                primary sources the chapter relies on and the specific claims a reader should be able to check.
                The ledger states the date the law is meant to be correct as at.
              </p>
              <p>To verify a chapter you:</p>
              <ol>
                <li>Read the chapter and its ledger.</li>
                <li>Check each claim against the primary source: the regulator's own publication, the legislation, or official guidance. Law-firm summaries and news reports help you find things but are not the source.</li>
                <li>Record, for each claim, whether it is correct, wrong, out of date or not supported by the cited source, with the paragraph or page you relied on.</li>
                <li>Flag anything in the chapter that should be a claim but is not in the ledger.</li>
              </ol>
              <p>
                A maintainer then updates the chapter and the ledger. When every claim has been checked and the
                fixes are in, the chapter's status moves to <em>verified</em>, with your name (or anonymous credit)
                and the date in the ledger.
              </p>
              <p>
                Verification is a check of accuracy against sources as at a date. It is not legal advice, and it does
                not mean your employer endorses the text.
              </p>
            </div>
            <div class="mt-5 flex flex-wrap gap-3">
              <div v-for="s in statuses" :key="s" class="flex items-start gap-2 text-sm max-w-xs">
                <StatusBadge :status="s" class="shrink-0" />
                <span class="text-gray-600">{{ CHAPTER_STATUS[s].description }}</span>
              </div>
            </div>
          </section>

          <section id="forms">
            <h2 class="text-3xl mb-1">Ways to help</h2>
            <div class="rule-gold mb-4" />
            <div class="grid gap-4 sm:grid-cols-2">
              <a
                v-for="f in forms"
                :key="f.form"
                :href="issueFormUrl(f.form)"
                target="_blank"
                rel="noopener"
                class="card p-5 hover:border-gold hover:shadow-sm transition-all block"
              >
                <h3 class="text-2xl mb-1">{{ f.title }}</h3>
                <p class="text-sm text-gray-600 mb-3">{{ f.text }}</p>
                <p class="text-xs text-ink font-medium">Open {{ f.form }}.yml &rarr;</p>
              </a>
            </div>
            <p class="mt-4 text-sm text-gray-600">
              Each chapter page also has a <em>Verify this chapter</em> button and a <em>Report an error</em> link that open
              these forms with the chapter filled in. To propose a new jurisdiction, see <NuxtLink to="/series" class="underline decoration-gold">the series</NuxtLink>.
            </p>
          </section>

          <section id="roles">
            <h2 class="text-3xl mb-1">Roles</h2>
            <div class="rule-gold mb-4" />
            <dl class="grid gap-x-8 gap-y-4 sm:grid-cols-2">
              <div v-for="r in roles" :key="r.id">
                <dt class="font-semibold text-ink-900">{{ r.name }}</dt>
                <dd class="text-sm text-gray-600">{{ r.text }}</dd>
              </div>
            </dl>
          </section>

          <section id="credit">
            <h2 class="text-3xl mb-1">How credit works</h2>
            <div class="rule-gold mb-4" />
            <div class="prose max-w-none">
              <ul>
                <li>Every contributor is credited in the acknowledgements of the book and on the <NuxtLink to="/credits">credits page</NuxtLink>, grouped by role. Verifiers are also named against each chapter they verified.</li>
                <li><strong>Anonymous credit.</strong> If you would rather not be named, you are credited by a role description you choose, for example "a model-risk lead at a UK bank". Your GitHub login and name are then left out of the published credits.</li>
                <li>Your affiliation is shown only if you ask for it. Practitioners' views are their own and not their employer's.</li>
                <li>Credit is recorded in <code>contributors.yml</code>. Add yourself in the pull request with your contribution, or ask a maintainer to add you.</li>
              </ul>
            </div>
          </section>

          <section id="licence">
            <h2 class="text-3xl mb-1">Licence and sign-off</h2>
            <div class="rule-gold mb-4" />
            <div class="prose max-w-none">
              <p>
                Book text, LaTeX and web content are licensed under CC BY-NC-SA 4.0; code is licensed under Apache-2.0.
                You keep the copyright in your contribution.
              </p>
              <p>
                Commits are signed off under the Developer Certificate of Origin 1.1 (<code>git commit -s</code>).
                The sign-off also grants Esploro Group Press a perpetual, worldwide, non-exclusive, royalty-free licence
                to publish, adapt and distribute your contribution in any edition of the series, including paid print
                and ebook editions, with credit.
              </p>
            </div>
          </section>
        </div>

        <aside class="space-y-4 lg:sticky lg:top-24 self-start">
          <div class="card p-5">
            <h2 class="text-2xl mb-2">Start here</h2>
            <p class="text-sm text-gray-600 mb-4">Pick a chapter in your field, open its verification panel and check the listed claims.</p>
            <div class="flex flex-col gap-2">
              <NuxtLink v-for="b in BOOK_LIST" :key="b.id" :to="b.path" class="btn-outline justify-between">
                {{ b.title }} <span aria-hidden="true">&rarr;</span>
              </NuxtLink>
            </div>
          </div>
          <div class="card p-5 text-sm text-gray-600">
            <p>
              Never include confidential, client or employer information in an issue or pull request.
              Anything you submit is public.
            </p>
          </div>
        </aside>
      </div>
    </section>
  </div>
</template>
