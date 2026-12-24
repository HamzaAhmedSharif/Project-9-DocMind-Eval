"""License scan (P0 gate 6): zero >=25-word runs from non-CC-BY papers.

Scope, stated plainly: full paper texts are not in this repo, so
the scan checks committed text files against hashed 25-word
grams derived from the 35 known non-CC-BY evidence sentences
(the verbatim text formerly in evidence_sentences.jsonl; only
sha256 hashes of normalized 25-word windows are stored here,
111 grams). Sealed generation files
(evaluation/results/generations_*.jsonl) are excluded: they are
model outputs, hash-sealed, and some answers quote context;
editing them would break the seal. That exclusion is disclosed
in NOTICE. Everything else tracked must have zero hits.
"""

import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAM_HASHES = {
    "021204f9d8656546b5c79dedec9eca4fcee8ecd99c53a5d4df6534be8f0aa296",
    "034886cbcbfc7012bdb54ca6ba1d5a438e3cb89b714048a65be04558427274d8",
    "03e623bc0c8ee95f31d8943a8a80f5c2727fff21b7a12200559f0a856978645c",
    "0586b9390eb1b79b553d9373d01259151b8089add98f4554c7d719cdcf1ef746",
    "084db433a58f493d1c2cfb1d865d9c84bf58d13d357efef1b03bbf091b3738c6",
    "08bf846c03b5d7f0542ee918e8da3b3c784a9855b1dfba0f582233ad42a7c6c2",
    "0b76db39e800a4ec50fd86477279306ffe95c3721ef2d748fe0aa5d93b5c171e",
    "0becb1728626fc90084256a2a34ea8d24f30a2e22033373be5900914c8491ae4",
    "0da8a3e30407236f35deded434a6c092a83c28bc7347bbde34d3c4352c9ac7d2",
    "10652473cf15558fd00802dd9344c2be22a92e77ef6b83e675d3949a12611100",
    "1656b40debe1db6e9d6d24afee83491ad4d30e8cc64e32dc21603b339b5e8e1b",
    "1a8dce5b7dfccc3491fe96e595897a8ded645c306fa0c6727400e7caf19f48c5",
    "1c94d540347bf881c6927367f6a667c37a50af4775a9683df8d5501307114b8d",
    "1e79b045498100f4b4f07a161e6064215ccd122147c6745cc403cccc86cdd1ea",
    "1f0c1f4e7a8750a435e6d4a0bf0255b33671f9c95f25815087f8b303412a7d86",
    "20835db1c3e8c12a60bdbd7af913410101d793467e7a1e381a864d0b130e7d57",
    "23f4b75185f47dd56b158ded5ff71bb0b7e2ca5eb9ef886351feb218f11448b6",
    "254c088dc5f6f9a129def00b9cd18d120d9b73cfa0bebb7fc88dfa19fb724df9",
    "2b37eb0a687c72858d11ddf719be402d0a19035102333a1ac345a23732fa5798",
    "2b83f5637720b08dcff056c44060b9c9d5eaf47daec33da00401e3a17fd02845",
    "311b272c08241eba0c38b8b63fe8c28ac51b1f35e47efeb81be7619b8df93cf8",
    "31272d05bcbcec7f573243877277008cb378893589bec094a6b7b02fef1eff8d",
    "376b76c7146b458485ac6bde61f539df97833802859ae482b25d4321119fd315",
    "376f67ca91f9f05a6bbb5b59b0f492b19d892aac176d541fb6c207bb49a2ae53",
    "38fe6f7eb7b07f93d4f3599e60dc134dd9c49819c3493d21872460c0ec4f8df0",
    "3aa2823f1d1b2969f8e6b19da57b916987e25e50fe349c25b4bb5d5b9a002a65",
    "3abbf97820dd333c54dd5bf4043d3a3b63d1d00e022f976e2fec416da4171d87",
    "3eb86837fadf59ab23d8876eb0c7f132f7309df39c3afd172d8b8dc48e1d1717",
    "4151299e23bd1cab70b314b00bee3e43d64d27ca2223e6e4579238be65f80282",
    "417070ca287561818cb0ecc5a939754758d4c8f78f1d4ad0c0a0e5fcb39b650c",
    "4444286fb7e0801d26474345aa4d3b20c3539cceb4a32208d29feec45c54c8fc",
    "44453452a6166f424f36108670cfc2bb94371cd1f505a07920840e7b84130628",
    "47126ac2f4f95655aa27e3093a9d41ab9f3bd86b7e7a30b87185a3195c47a5d1",
    "4974c915061d25fe36a2d958aedb9033c8e3b90d552be084db68270a9dd508f0",
    "49cafdd2aba78b9709bafb4ef87dfc3d05e2bf520510b27313cfbb17176be5ac",
    "49fd9e964cce0f1c97d12431e39d0c3a8d8e89fe2f18731cd7843c1eaa740b88",
    "4b37dfb242a25e740c14a09d4010dc649029b2ad91935fd10a62e7051e02301e",
    "4b3eb4dea0186c0ec7b95f8a36e1bf7d1370b596f6f613463500a8a781788113",
    "4c41cbdbd15d6a8e71fedb5ce5119c74d83e6f8a29609fd6655c4dec60bf7535",
    "520d0b8088251fecce2fe640727234482bb3dd25ada47e594daedf52df9d42d6",
    "59795bfc26a8c6de6756403cb77a38718c7641f8dc4f092822102396261885ff",
    "5b014387fe02a6a492f810849fab69a6aa4deb6650572ac5d9da9e33bfd2bd73",
    "5d1d400155c193b123d744def8dc2b0521fcc5df5008cd3abaa348a2097e841a",
    "5e0bdd4253a8e21883a4584ef30b09b1857f09fdd020ff7c62e01c08841b59f7",
    "6290ff1fddbc12d768c23cb642615b92b836f9db4b4aa846c4f1b728a1123d31",
    "65031ec1e83255dd1403016fc5023e9a90a046601fdf725c0093bb77ad7a479c",
    "667ed3c18d1fe4cb29458a34a169bfece385f7c1ccb4294d36f7312790ce1814",
    "67c09719bc6d2dbc926239ac5b590cef0fe8070247c4123b1f59b579229f1bdc",
    "68cf4755f3ab0bd9ea903397fede179e0cebf5243f0145ae389bcf80591c5624",
    "69778660741c092067a2cc3e3b0ec96612a8fd826e4fea9170284390208059ce",
    "6a0dc7eab9c5b5d89b0cf48c677aea80ba999456f133efddae37b9dafc85c656",
    "6bf210e3b98c8f9b5bfec60b2c88c6bda7b6856dd27d9d160a797568955735da",
    "6c6d0e8a039e567e24ba0927e4d9bd91a6679c563686439d3e0ab39628f585b7",
    "6f463409294cccca73838d3a45c06804144be3508ed772c13e8518332098470a",
    "6f67bc9f6c7cf167be7939e17671bada3e1c9a291c76ed1f4ea47e09743d4150",
    "6fd9ea883379e6b3ec43cf3aa1004a12c0c3b43399a9349a057c24f51ee66a7c",
    "72971c64e51d767ea143e027e03f760fd0fc5b316687426ea24c19eeff2365f5",
    "73d4c9ce6c29f4bd976c883ea2e5ba8b36ef7fb4cd81f784f529eba99aa3bc54",
    "7466a7522e6c69ebe4f858082a0053782c93de929de85934f7eb0c91f88f7998",
    "75a546d9350f2ac6b0fdc7cb132211072f154fe8ac74cb4e5dfd20751637516a",
    "776b6bea68ba39a75652319e401805b07ae2eea4b7441b909a9244ff08551f3b",
    "7b18300edaef21f4831e589b0327e1c0d564336b716685108b55ee8649b7f7bb",
    "7d6eee021753584a70717c6f6ee4776216cc2ae68bfaec9f6b5f5f1a59ffeb2d",
    "83c8446a47f598ace9e64949a3cfb0e55b8021db91e62e8cb0358945fa0b49ff",
    "83f37d8121e62b83425cef7a07061589b88f5cf9210f579ba243939ca61ef87c",
    "866c3592948c3cd7f0a8c2ce99a0c8acf09dd952d8eba7c7b5dff0963dc9186a",
    "87721f2eb6c88ab861186905ce4f360cd2fd7604e4b9c12503ca41278b7ce92a",
    "8844b65887bcc0d8dd09175cbd09d2bab37754b33b7034f8d2c5efd8d6ad2673",
    "90fe6448a0e959d4f51ad02acecc087cfe6b0973cadf5c4df67bccb81243e33c",
    "961c2c30718d6be8a0892414586c9866124dfeef835386c2a8d4bdabe6210006",
    "998affb1654de93bc84bd7c6c08e8619f5839b9199f32793f504105cecffce0e",
    "99eca8f694ea68a48d9f915d8eef98394fee38e16a5931cd4344470bba245c4e",
    "9bc8c96fd071f64ec6bc768ff9a903fd52f111a49fadd949aec73c205b8c37d9",
    "9df3220da6c86edca40e8c0e617cf21b2b1cc2ed3a80a35112aa4528dc36f093",
    "9f8238060dc4cd12d458c162300f6b4e15d360c0bcce16a409ec575d8e752d86",
    "a0969ad35d455031a067f864711553d638263dfcc04057e614056cfe5e6c5fec",
    "a17222e1327f8d77f4a9b5bac781d12b4d67b159cc820a9908fd381f461bf283",
    "ac24fe2313cf641ba92e88deaa629ee85f99d6e2f937b501982a55fb5bcc6287",
    "ad9b3c945d70669efc8b1b5d045f257ea5bc9a03be4ad84c874339ba1ff3735b",
    "ade4ca186a512d05e2c86d61dd462ee01aadec892ce8488e0ec496d2ee036d5d",
    "b15871e484f506a81049cd7594d64174e7c73ada45a0ba23b8bd2a53a4897bc7",
    "b26f0bedbafc8c4604ffe2e3e95c647c39e09959416e04709b269d934e4afb31",
    "b4b8e0f5891740c96af796d38af3cf0666234fabfed67e8d5a371ff53427832d",
    "b4de0d7e824d989f829793db629cdec4335917d28ce98ae974b9f9a671f3c8f9",
    "b586a79f92e4dc52072ccf1d0ce992788c012ec4e17cce7b63cceb87cce7040e",
    "b8152de19ce265877c4ff95a385bdbf77981dec5b251b4084ebbf009da9634f6",
    "bfc54501fd20742cd1ba4b47cb08689a3ac4f064d815b5e692cf60ba5d22c804",
    "c852637affd0daf64c339a431ecd58ee90843e895f608bc5111f0f314dd0acc0",
    "d1d1369c0f366b8c65e720d2e23cf3ff07598155df0e3e7e372c1d4fb90cc23c",
    "d3892477c412910d6438247196183ae7d67e638e1276d4f959b53f6b54e590a4",
    "d6fabc2a4b7ea1ac987227c5566992f1e0ce5c430c036ae8213d5a5eeb52941b",
    "d7cd76f93ae1e5b05eb3f315ebd3b0298a1a5b9122f4fea1a7472d988263ec77",
    "d8e7a2398ce686406158ad6c11be5ec8e66fb107ffa08bd7be2959707ad0295c",
    "ddf5d5e31fd146dd28287bce6c58d0117febf5566d54ea5840972ad91e6ece08",
    "df33363f05def9ecf9ecaaca8c7d6ec8b5095ddd400863be67b0ae3d0483368f",
    "dfeacf57ad1c37bf9ef21b3ec41dfcc56bd44352f6dd6b8eef3c7a800481bac4",
    "e19fa0acbd3c290e6dccf10b86c9b8989dc1180dde917c3ed005cc717163798c",
    "e42f1b84bd751a2542a26ff3d227bf0184b6d876690291c4b8229fa2513452e3",
    "e550356f4e949e26ea39d825d0c19551ab29918db08dc59055d291fd5dd7c9c4",
    "e5c12c12c3677f1111f797e5316e1e6591bf72fa994944c20fb8735160db9227",
    "e6777b1a07b697bee1f26121aaeaf44b2151a932d2370d8ae930c771b2f8d09a",
    "ec57bb5cc5d6a106e1a291487ec4575089a8628c74c8025303301ed43c9c4b42",
    "ed0eb3d3d2fd89eba16a501dbca6717edc5ac669e3b6075650a414b46be376f4",
    "ef7e74d1fb943cd8849fe756d31131ef9445cb5d20c6c2000591e2b5d4c8c255",
    "f06a8a9268965f073a04ff0e84e5467fdfbca0735d213b1a7133e894f4676324",
    "f07c072d9a506f0377c1a7415d1093e3f7f50c109b601f1c6b633c63e4977db0",
    "f17ad007e63f0069c18096ca562558a49471e68d08a0027ab95421bb8b268e38",
    "f4866af2c1abe278ebcb1296641677825dff5bc559b4e5f2b8ab83b55d41fcd6",
    "f4f46800f727b3e379cebc08123cc9cd71af65942e5fd53b4fa94511792e183c",
    "fe866ec43fe45a66569ebe75e1ae4d409ea7a18c6ce8be4146e4ff25d8374265",
    "ff16fc20e31d7452ea5798bcf46fb82a537a1e8b995b2a312ff073d1a1c59eae",
}
import json as _json

_sh = ROOT / "evaluation/license_shingles.json"
if _sh.exists():
    GRAM_HASHES |= set(_json.loads(_sh.read_text(encoding="utf-8"))["hashes"])
EXCLUDE_PREFIXES = ("evaluation/results/generations_",)
BINARY_SUFFIXES = {".png", ".svg", ".pdf", ".pyc"}


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def main() -> int:
    tracked = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    problems = []
    for rel in tracked:
        if rel.startswith(EXCLUDE_PREFIXES) or Path(rel).suffix in BINARY_SUFFIXES:
            continue
        if rel == "scripts/license_scan.py":
            continue
        try:
            text = (ROOT / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        w = words(text)
        for i in range(len(w) - 24):
            digest = hashlib.sha256(" ".join(w[i : i + 25]).encode()).hexdigest()
            if digest in GRAM_HASHES:
                problems.append(f"{rel}: 25-word run from non-CC-BY evidence at word {i}")
                break
    for p in problems:
        print("license:", p)
    print("license scan clean" if not problems else "license scan FAILED")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
