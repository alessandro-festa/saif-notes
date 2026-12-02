<h1>SAIF <em>Notes</em></h1>
<span class="cover-tag">Your handy guide to SUSE AI Factory and SAIF with NVIDIA</span>
<p class="lead">How SUSE AI Factory works and everything it stands on, explained in simple words with sketch diagrams. From the operator and its resources to the GPU Operator, NIM, Rancher and the apps you deploy.</p>
<p class="unofficial"><strong>Unofficial, community-maintained, unsupported.</strong> Not official SUSE documentation and not endorsed by SUSE or NVIDIA. For authoritative information see the official <a href="https://documentation.suse.com/">SUSE documentation</a>.</p>

```diagram
grid 165 50 34 44
node r 1,0 "Rancher Prime" "your clusters" b
node s 1,1 "SUSE AI Factory" "operator + extension" y
node a 0,2 "SUSE AI Library" "AppCo: vLLM, Open WebUI…" g
node b 1,2 "Blueprints" "chatbot, RAG, endpoint" p
node n 2,2 "NVIDIA AI Library" "NIM, Run:ai, NeMo…" n
node g 1,3 "GPU clusters" "RKE2 + GPU Operator" g
edge r -> s
edge s -> a
edge s -> b
edge s -> n
edge b -> g
```

<div class="cover-grid">
<div class="cover-card check"><h3>What's inside?</h3><ul>
<li>What SAIF is and how it's built</li><li>Install, credentials and Settings</li><li>Apps, blueprints and workloads</li><li>The five custom resources</li><li>Air-gap and RBAC</li><li>NVIDIA GPU and Network Operators</li><li>NIM, NeMo, Dynamo, Run:ai, OpenShell</li><li>SLES, RKE2, Rancher, Fleet, storage</li><li>AppCo and the AppCo Python libraries</li><li>Ollama, vLLM OpenAI, Open WebUI, LiteLLM…</li></ul></div>
<div class="cover-card dots"><h3>Why these notes?</h3><ul>
<li>Grounded in the public SAIF source code</li><li>One diagram per idea</li><li>SAIF and SAIF with NVIDIA side by side</li><li>Quick revision page</li><li>Works offline, light and dark</li></ul></div>
</div>
