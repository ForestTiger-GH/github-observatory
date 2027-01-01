# Source service and evidence of origin

The same source can answer a repository lookup and refuse an audience request. Its response is an observation within the access used, with its own limits on completeness.

Candidate allocation · GHO / A01 · A70 · same Git edition for all references. Scope covers authorized GitHub service reads and authorized access to measured Git objects. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000070 Source service and evidence of origin

**1.1.** `#R01` **FIXED.** The API provider controls account identity, visible records, endpoint answers, pagination, restriction signals and access at each request. Preserve the actual answer or absence, its service scope and any limits as input to qualification. A caller cannot require that a set of successful page responses was one atomic snapshot.

**1.2.** `#R02` **FIXED.** The Git provider controls access to the actual references, advertisements and available objects. A later advertisement can legitimately differ from the pin. The required proof concerns the original selection or that exact pinned read. A missing object, incomplete history or refusal must remain distinguishable from positive empty evidence.

## 2. Interfaces and authority

**2.1.** `#P01` **Source response.** Receive one authorized read at the bound origin with requested contract version, observer, endpoint and exact selector including page. Return status, restrictions, address and the available representation with continuation and error information. Data can be malformed or incomplete. No availability, historical persistence or particular permission is assumed. The caller times and limits the exchange. Apply #R01.

**2.2.** `#P02` **Git transfer.** Under the chosen identity and access scope supply reference and object-format evidence and requested objects or qualified limits. Keep object type and full identity. No promise of completeness follows from transport completion. Stop unsupported access without switching identity or interpreting measured content as instructions. Apply #R02.

## 3. Direct dependencies

This role provides the stated interface. It initiates no calls to other elements in this allocation.

## 4. Invariants and challenges

**4.1.** `#I01` Neither service is the source of the Observatory's decision to retain, repeat, publish or expose an observation. Neither may receive an Observatory destination credential.

**4.2.** `#V01` Test #R01 with a successful repository page followed by a denial of its continuation. The first page survives as qualified input only. Under #R02 return a tag without a resolved default. No empty result follows. A complete authorized public advertisement with no references has a different scope and outcome.

**Boundary choice.** A generic success adapter could simplify callers but would hide rate signals on an unusable reply or turn a shallow graph into a complete one. Share transport only if the independent contracts, access and negative evidence survive.
