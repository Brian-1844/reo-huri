package pf.reohuri

/**
 * Références bibliques : « John three sixteen », « John 3.16 », « Mark 1045 »
 * deviennent « John 3:16 », « Mark 10:45 ».
 *
 * Travaille sur la liste de mots minutés, avant la ponctuation : les mots d'une
 * référence sont « verrouillés » pour que le modèle de ponctuation n'y coupe pas
 * de phrase. Double exact de references.py (version ordinateur).
 */
object References {

    private class Livre(val nom: String, val entendus: List<String>, val chapitres: Int)

    private val LIVRES = listOf(
        Livre("Genesis", listOf("genesis"), 50), Livre("Exodus", listOf("exodus"), 40),
        Livre("Leviticus", listOf("leviticus"), 27), Livre("Numbers", listOf("numbers"), 36),
        Livre("Deuteronomy", listOf("deuteronomy"), 34), Livre("Joshua", listOf("joshua"), 24),
        Livre("Judges", listOf("judges"), 21), Livre("Ruth", listOf("ruth"), 4),
        Livre("Samuel", listOf("samuel"), 31), Livre("Kings", listOf("kings"), 25),
        Livre("Chronicles", listOf("chronicles"), 36), Livre("Ezra", listOf("ezra"), 10),
        Livre("Nehemiah", listOf("nehemiah"), 13), Livre("Esther", listOf("esther"), 10),
        Livre("Job", listOf("job"), 42), Livre("Psalm", listOf("psalm", "psalms"), 150),
        Livre("Proverbs", listOf("proverbs"), 31), Livre("Ecclesiastes", listOf("ecclesiastes"), 12),
        Livre("Song of Solomon", listOf("song of solomon", "song of songs"), 8),
        Livre("Isaiah", listOf("isaiah"), 66), Livre("Jeremiah", listOf("jeremiah"), 52),
        Livre("Lamentations", listOf("lamentations"), 5), Livre("Ezekiel", listOf("ezekiel"), 48),
        Livre("Daniel", listOf("daniel"), 12), Livre("Hosea", listOf("hosea"), 14),
        Livre("Joel", listOf("joel"), 3), Livre("Amos", listOf("amos"), 9),
        Livre("Obadiah", listOf("obadiah"), 1), Livre("Jonah", listOf("jonah"), 4),
        Livre("Micah", listOf("micah"), 7), Livre("Nahum", listOf("nahum"), 3),
        Livre("Habakkuk", listOf("habakkuk"), 3), Livre("Zephaniah", listOf("zephaniah"), 3),
        Livre("Haggai", listOf("haggai"), 2), Livre("Zechariah", listOf("zechariah"), 14),
        Livre("Malachi", listOf("malachi"), 4), Livre("Matthew", listOf("matthew"), 28),
        Livre("Mark", listOf("mark"), 16), Livre("Luke", listOf("luke"), 24),
        Livre("John", listOf("john"), 21), Livre("Acts", listOf("acts"), 28),
        Livre("Romans", listOf("romans"), 16), Livre("Corinthians", listOf("corinthians"), 16),
        Livre("Galatians", listOf("galatians"), 6), Livre("Ephesians", listOf("ephesians"), 6),
        Livre("Philippians", listOf("philippians"), 4), Livre("Colossians", listOf("colossians"), 4),
        Livre("Thessalonians", listOf("thessalonians"), 5), Livre("Timothy", listOf("timothy"), 6),
        Livre("Titus", listOf("titus"), 3), Livre("Philemon", listOf("philemon"), 1),
        Livre("Hebrews", listOf("hebrews"), 13), Livre("James", listOf("james"), 5),
        Livre("Peter", listOf("peter"), 5), Livre("Jude", listOf("jude"), 1),
        Livre("Revelation", listOf("revelation", "revelations"), 22)
    )

    /** Livres qui existent en plusieurs parties : 1 Samuel, 2 Kings, 3 John… */
    private val NUMEROTES = mapOf(
        "Samuel" to 2, "Kings" to 2, "Chronicles" to 2, "Corinthians" to 2, "Thessalonians" to 2,
        "Timothy" to 2, "Peter" to 2, "John" to 3
    )

    /** Chapitres maximum quand le livre est précédé d'un numéro (1 John, 2 Peter…) */
    private val CHAPITRES_NUMEROTES = mapOf(
        "John" to 5, "Peter" to 5, "Samuel" to 31, "Kings" to 22, "Chronicles" to 36,
        "Corinthians" to 16, "Thessalonians" to 5, "Timothy" to 6
    )

    /** Noms qui sont aussi des prénoms ou des mots courants : « John three » seul n'est pas converti */
    private val AMBIGUS = setOf(
        "Numbers", "Judges", "Ruth", "Job", "Daniel", "Joel", "Amos", "Jonah", "Micah", "Matthew",
        "Mark", "Luke", "John", "Acts", "Titus", "James", "Peter", "Jude", "Samuel", "Kings",
        "Timothy", "Esther", "Ezra", "Hosea", "Joshua", "Philemon"
    )

    private val PREFIXES = mapOf(
        "first" to 1, "1st" to 1, "1" to 1, "second" to 2, "2nd" to 2, "2" to 2, "ii" to 2,
        "third" to 3, "3rd" to 3, "3" to 3, "iii" to 3
    )

    private val UNITES = mapOf(
        "zero" to 0, "one" to 1, "two" to 2, "three" to 3, "four" to 4, "five" to 5, "six" to 6,
        "seven" to 7, "eight" to 8, "nine" to 9
    )
    private val DIZ_SPECIALES = mapOf(
        "ten" to 10, "eleven" to 11, "twelve" to 12, "thirteen" to 13, "fourteen" to 14,
        "fifteen" to 15, "sixteen" to 16, "seventeen" to 17, "eighteen" to 18, "nineteen" to 19
    )
    private val DIZAINES = mapOf(
        "twenty" to 20, "thirty" to 30, "forty" to 40, "fifty" to 50, "sixty" to 60,
        "seventy" to 70, "eighty" to 80, "ninety" to 90
    )

    private val CHIFFRES = Regex("""^(\d{1,4})(?:[:.](\d{1,3}))?(?:[-–](\d{1,3}))?$""")
    private val BORD_G = Regex("""^[^\w]+""")
    private val BORD_D = Regex("""[^\w]+$""")
    private val FIN = Regex("""[.?!…]$""")
    private const val VERSET_MAX = 176

    /** Nombre lu : valeur, verset (« 3:16 »), fin de plage (« 4-7 »), mots lus, écrit en chiffres ? */
    private class Nombre(val valeur: Int, val verset: Int?, val fin: Int?, val lus: Int, val chiffres: Boolean)

    private fun cle(texte: String): String =
        BORD_D.replace(BORD_G.replace(texte.lowercase(), ""), "")

    /** Livre qui commence à i : (index dans LIVRES, nombre de mots lus) ou null. */
    private fun livre(cles: List<String>, i: Int): Pair<Int, Int>? {
        var meilleur: Pair<Int, Int>? = null
        for (k in LIVRES.indices) {
            for (e in LIVRES[k].entendus) {
                val parties = e.split(" ")
                if (i + parties.size > cles.size) continue
                if (cles.subList(i, i + parties.size) == parties &&
                    (meilleur == null || parties.size > meilleur.second)
                ) meilleur = k to parties.size
            }
        }
        return meilleur
    }

    /** Nombre de 0 à 99 écrit en lettres : (valeur, mots lus) ou null. */
    private fun sousCent(cles: List<String>, i: Int): Pair<Int, Int>? {
        if (i >= cles.size) return null
        val w = cles[i]
        if (w.contains("-")) {                       // « thirty-eight »
            val a = w.substringBefore("-")
            val b = w.substringAfter("-")
            val d = DIZAINES[a]
            val u = UNITES[b]
            return if (d != null && u != null && u > 0) (d + u) to 1 else null
        }
        DIZ_SPECIALES[w]?.let { return it to 1 }
        val d = DIZAINES[w]
        if (d != null) {
            val u = if (i + 1 < cles.size) UNITES[cles[i + 1]] else null
            return if (u != null && u > 0) (d + u) to 2 else d to 1
        }
        UNITES[w]?.let { return it to 1 }
        return null
    }

    /** Nombre de 0 à 999 écrit en lettres : (valeur, mots lus) ou null. */
    private fun nombreLettres(cles: List<String>, i: Int): Pair<Int, Int>? {
        if (i >= cles.size) return null
        if (i + 1 < cles.size && cles[i + 1] == "hundred" && (cles[i] == "a" || UNITES.containsKey(cles[i]))) {
            val centaines = if (cles[i] == "a") 1 else UNITES.getValue(cles[i])
            if (centaines == 0) return null
            val j = i + 2
            if (j < cles.size && cles[j] == "and") {
                val reste = sousCent(cles, j + 1)
                return if (reste != null) (centaines * 100 + reste.first) to (3 + reste.second)
                else (centaines * 100) to 2
            }
            val reste = sousCent(cles, j)
            return if (reste != null) (centaines * 100 + reste.first) to (2 + reste.second)
            else (centaines * 100) to 2
        }
        return sousCent(cles, i)
    }

    private fun nombre(cles: List<String>, i: Int): Nombre? {
        if (i >= cles.size) return null
        val m = CHIFFRES.find(cles[i])
        if (m != null) {
            return Nombre(
                m.groupValues[1].toInt(),
                m.groupValues[2].takeIf { it.isNotEmpty() }?.toInt(),
                m.groupValues[3].takeIf { it.isNotEmpty() }?.toInt(), 1, true
            )
        }
        val r = nombreLettres(cles, i) ?: return null
        return Nombre(r.first, null, null, r.second, false)
    }

    /** « 1045 » après Mark -> (10, 45) : seul découpage valide, sinon null. */
    private fun decouper(n: Int, chapitres: Int): Pair<Int, Int>? {
        val s = n.toString()
        val possibles = mutableListOf<Pair<Int, Int>>()
        for (k in 1 until s.length) {
            val a = s.substring(0, k)
            val b = s.substring(k)
            if (b.startsWith("0")) continue
            if (a.toInt() in 1..chapitres && b.toInt() in 1..VERSET_MAX) possibles += a.toInt() to b.toInt()
        }
        return if (possibles.size == 1) possibles[0] else null
    }

    /** Essaie de lire une référence à partir de i : (texte, mots lus) ou null. */
    private fun lireReference(cles: List<String>, i: Int): Pair<String, Int>? {
        var j = i
        var prefixe: Int? = null
        if (PREFIXES.containsKey(cles[j]) && j + 1 < cles.size) {
            prefixe = PREFIXES.getValue(cles[j])
            j++
        }
        val (k, nLivre) = livre(cles, j) ?: return null
        val nom = LIVRES[k].nom
        var chapitres = LIVRES[k].chapitres
        if (prefixe != null) {
            val maxNum = NUMEROTES[nom] ?: return null
            if (prefixe > maxNum) return null
            chapitres = CHAPITRES_NUMEROTES[nom] ?: chapitres
        } else if (nom in setOf("Corinthians", "Thessalonians", "Chronicles", "Kings")) {
            return null                              // « Corinthians » sans numéro : on ne devine pas
        }
        val titre = (if (prefixe != null) "$prefixe " else "") + nom
        j += nLivre

        var motChapitre = false
        if (j < cles.size && (cles[j] == "chapter" || cles[j] == "chapters")) {
            motChapitre = true
            j++
        }
        val a = nombre(cles, j) ?: return null
        var chap = a.valeur
        var verset = a.verset
        var fin = a.fin
        val chiffres = a.chiffres
        j += a.lus

        if (verset == null && fin == null) {
            if (j < cles.size && (cles[j] == "verse" || cles[j] == "verses")) {
                val b = nombre(cles, j + 1) ?: return null
                if (b.verset != null) return null
                verset = b.valeur
                fin = b.fin
                j += 1 + b.lus
            } else if (!motChapitre) {
                val b = nombre(cles, j)
                if (b != null && b.verset == null && b.chiffres == chiffres) {
                    verset = b.valeur
                    fin = b.fin
                    j += b.lus
                }
            }
            if (verset != null && fin == null && j + 1 < cles.size &&
                (cles[j] == "through" || cles[j] == "thru" || cles[j] == "to")
            ) {
                val c = nombre(cles, j + 1)
                if (c != null && c.verset == null && c.fin == null) {
                    fin = c.valeur
                    j += 1 + c.lus
                }
            }
        } else if (verset == null && fin != null) {
            return null                              // « 4-7 » juste après le livre : on ne devine pas
        }

        if (verset == null) {
            if (chap > chapitres && chiffres && !motChapitre) {
                val d = decouper(chap, chapitres) ?: return null   // « Mark 1045 » -> Mark 10:45
                chap = d.first
                verset = d.second
            } else if (chap !in 1..chapitres) {
                return null
            } else if (motChapitre) {
                return "$titre chapter $chap" to (j - i)
            } else if (chiffres || (nom in AMBIGUS && prefixe == null)) {
                return null                          // déjà en chiffres, ou « John three » (prénom ?)
            } else {
                return "$titre $chap" to (j - i)
            }
        }
        if (chap !in 1..chapitres || verset !in 1..VERSET_MAX) return null
        if (fin != null && !(verset < fin && fin <= VERSET_MAX)) return null
        val texte = "$titre $chap:$verset" + if (fin != null) "-$fin" else ""
        return texte to (j - i)
    }

    /** « verse thirty eight » -> « verse 38 », « verses four through seven » -> « verses 4-7 ». */
    private fun lireVerset(cles: List<String>, i: Int): Pair<String, Int>? {
        val mot = cles[i]
        val a = nombre(cles, i + 1) ?: return null
        if (a.chiffres || a.verset != null) return null
        val valeur = a.valeur
        val lus = 1 + a.lus
        if (valeur !in 1..VERSET_MAX) return null
        if ((mot == "verse" || mot == "verses") && i + lus + 1 < cles.size &&
            (cles[i + lus] == "through" || cles[i + lus] == "thru" || cles[i + lus] == "to")
        ) {
            val c = nombre(cles, i + lus + 1)
            if (c != null && !c.chiffres && valeur < c.valeur && c.valeur <= VERSET_MAX) {
                return "$mot $valeur-${c.valeur}" to (lus + 1 + c.lus)
            }
        }
        return "$mot $valeur" to lus
    }

    /** Remplace les références trouvées ; les mots d'une référence sont verrouillés. */
    fun convertir(mots: List<Mot>): MutableList<Mot> {
        val cles = mots.map { cle(it.texte) }
        val sortie = mutableListOf<Mot>()
        var i = 0
        while (i < mots.size) {
            var r: Pair<String, Int>? = null
            if (cles[i].isNotEmpty()) {
                r = lireReference(cles, i)
                if (r == null && cles[i] in setOf("verse", "verses", "chapter", "chapters")) r = lireVerset(cles, i)
            }
            if (r != null) {
                // Une fin de phrase au milieu (« … to Mark. Ten people … ») : ce n'est pas une référence
                val lus = r.second
                if ((0 until lus - 1).any { FIN.containsMatchIn(mots[i + it].texte) && !CHIFFRES.matches(cles[i + it]) }) {
                    r = null
                }
            }
            if (r == null) {
                sortie += mots[i]
                i++
                continue
            }
            val (texte, lus) = r
            val debut = BORD_G.find(mots[i].texte)
            val fin = BORD_D.find(mots[i + lus - 1].texte)
            val parties = texte.split(" ").toMutableList()
            if (debut != null) parties[0] = debut.value + parties[0]
            if (fin != null) parties[parties.size - 1] = parties.last() + fin.value
            val t0 = mots[i].t
            val t1 = mots[i + lus - 1].fin
            for (n in parties.indices) {
                sortie += Mot(t0, t1, parties[n], if (n == parties.size - 1) 2 else 1)
            }
            i += lus
        }
        return sortie
    }
}
