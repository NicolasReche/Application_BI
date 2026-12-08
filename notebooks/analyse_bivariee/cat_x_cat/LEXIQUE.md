## Lexique et formules

*Aide : texte produit avec Claude Code (IA), 07/12/2026.*

**La question de départ : les deux variables sont-elles liées ?** L'exemple chiffré utilise la paire `chgt_dir` × `rdv` (72 810 entreprises).

### 1. Table de contingence (effectifs observés, O)

| | rdv = 0 | rdv = 1 | Total |
|---|---|---|---|
| chgt_dir = 0 | 53 195 | 6 772 | 59 967 |
| chgt_dir = 1 | 11 516 | 1 327 | 12 843 |
| Total | 64 711 | 8 099 | 72 810 |

### 2. Effectif attendu (E) : ce qu'on verrait sans aucun lien

**E = (total de la ligne × total de la colonne) / n**

Case (1, 1) : 12 843 × 8 099 / 72 810 ≈ 1 429, alors qu'on observe 1 327.

### 3. χ² et p-valeur : y a-t-il un lien ?

**χ² = ∑ (O − E)² / E** (somme sur toutes les cases) ; degrés de liberté = (lignes − 1) × (colonnes − 1). Exemple : χ² = 9,9.

La **p-valeur** est la probabilité d'obtenir un écart au moins aussi grand si les variables étaient indépendantes (hypothèse H0). Exemple : p = 0,0017. **Attention :** à pourcentages égaux, χ² grossit avec n ; avec 100 000 lignes, un écart minuscule devient « significatif ».

**Condition de validité (règle de Cochran)** : au moins 80 % des effectifs attendus ≥ 5 et aucun < 1. Sinon la p-valeur n'est pas fiable (colonne `conditions_chi2`).

### 4. V de Cramér : le lien est-il fort ?

**V = √( χ² / (n × k) )** avec k = min(lignes, colonnes) − 1. Exemple : √(9,9 / (72 810 × 1)) = 0,012.

V va de 0 (aucun lien) à 1 (une variable détermine l'autre). Il n'y a pas de seuil universel : on compare les V entre paires et on regarde les écarts de pourcentages.

**V corrigé (Bergsma)** : retire la part de V due au hasard, utile avec beaucoup de cases. φ² = max(0 ; χ²/n − (r − 1)(c − 1)/(n − 1)), r′ = r − (r − 1)²/(n − 1), c′ = c − (c − 1)²/(n − 1), **V corrigé = √( φ² / (min(r′, c′) − 1) )**, avec r lignes et c colonnes.

**À retenir : p dit si le lien existe, V dit s'il est important.**

### 5. Résidu standardisé ajusté : où est l'écart ?

**r = (O − E) / √( E × (1 − part de la ligne) × (1 − part de la colonne) )**

Exemple, case (1, 1) : r ≈ −3,1. Signe + : plus que prévu ; signe − : moins que prévu. Une case compte au-delà de 2 à 3 en valeur absolue.

### 6. Taux, intervalle de confiance, rapports

- **Taux** = nombre de « 1 » / effectif du groupe. Exemple : 11,29 % de rendez-vous sans changement de dirigeant, 10,33 % avec.
- **Intervalle de confiance à 95 % (Wilson)**, z = 1,96, p = taux observé, n = effectif du groupe : **( p + z²/2n ± z × √( p(1 − p)/n + z²/4n² ) ) / ( 1 + z²/n )**. Plus le groupe est petit, plus l'intervalle est large.
- **Rapport de taux** = taux du groupe 1 / taux du groupe 0. Exemple : 10,33 / 11,29 = 0,915.
- **Cote** = nombre de « 1 » / nombre de « 0 ». **Rapport de cotes** = cote du groupe 1 / cote du groupe 0. Exemple : (1 327 / 11 516) / (6 772 / 53 195) = 0,905.
- Pour les deux rapports, **1 = aucun lien**.
- **Test exact de Fisher** : même question que le χ² sur une table 2 × 2, calculée exactement (loi hypergéométrique).

### 7. Mesures qui utilisent l'ordre (variables ordinales)

- **Kruskal-Wallis** : les rangs sont-ils répartis pareil dans tous les groupes ? H = (12 / (n(n + 1))) × ∑ (Rᵢ² / nᵢ) − 3(n + 1), avec Rᵢ la somme des rangs du groupe i (corrigé des ex æquo). Force : **ε² = H / (n − 1)**, de 0 à 1.
- **ρ de Spearman** : corrélation linéaire calculée sur les rangs, de −1 à +1.
- **τ-b de Kendall** : on compare les entreprises deux à deux. C = paires classées dans le même ordre par les deux variables, D = en ordre inverse, Tx et Ty = ex æquo sur x seul ou y seul. **τ-b = (C − D) / √( (C + D + Tx)(C + D + Ty) )**.
- **γ de Goodman-Kruskal** : **γ = (C − D) / (C + D)** (ex æquo ignorés, donc plus grand que τ-b).
- **Tendance de Cochran-Armitage** : le taux monte-t-il ou descend-il régulièrement avec le rang sᵢ ? **Z = ∑ sᵢ (kᵢ − nᵢ p) / √( p(1 − p) × (∑ nᵢ sᵢ² − (∑ nᵢ sᵢ)² / n) )**, avec kᵢ le nombre de « 1 » au rang i, nᵢ son effectif et p le taux global. Signe = sens ; |Z| > 1,96 = significatif.

### 8. Beaucoup de tests : correction de Bonferroni

Avec 45 paires, certaines paraîtraient significatives par hasard. On exige alors **p < 0,05 / 45 ≈ 0,0011**. Les tableaux affichent les p-valeurs brutes ; dans les textes de lecture, cette correction n'est discutée que pour `chgt_dir` × `rdv` (où elle change la conclusion).

### 9. Ordre de lecture d'une paire

1. Les conditions du χ² sont-elles respectées ?
2. V : le lien est-il important ?
3. Résidus et taux : où se situe l'écart ?
4. Les effectifs sont-ils assez grands pour s'y fier ?
5. Une association n'est pas une cause.
