<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Repository catalogue of an invented project

The catalogue of a small project that is not LATTICE and writes its ontology as LATTICE's layers do. The suite in the folder above copies this project out of the checkout and runs LATTICE's literate and versioning tools over it.

```toml repository-catalogue
[conventions]
roles = ["spec", "examples"]
versioned = ["spec"]
artefact-directories = []

[conventions.kinds]
standalone = "a module of this project"
```

The project's own licences, link template and release register, which LATTICE's tools read in place of LATTICE's values.

```toml repository-catalogue
[conventions.licences]
data = "Apache-2.0"
documents = "CC-BY-4.0"

[conventions.links]
blob = "https://example.org/widgets/blob/{tag}/{path}"
tag-prefixes = [["ontologies"]]

[conventions.register]
path = "ontology-releases.md"
raw = "https://example.org/widgets/raw/{tag}/{path}"
```

```toml repository-catalogue
[catalogue]
schema = 1
modules = ["widget"]
```
