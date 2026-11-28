"""Brother Michel's two Fixt replies, restored. Found by the Gate 2 audit (docs/qa-gate2-save-audit.md, MS17, PM17).

0.10.0 gave Michel's `80 Advice` *"I know who attacked Montserrat. Assassins, out of the East..."* (`141 out of the east`), shown
once the assassin has been questioned, in place of vanilla's *"Do you know who attacked Montserrat and stole the relic?"*; 0.11.0
added the ring for a player Sahar sent north (`142 her word`). Both were in `BrotherMichel.DialogTree` through 2fe952b and are
absent from 7a15e11 (0.16.0 tier 6) onward, whose message does not mention them, together with the gate on vanilla's question.
Neither builder is in `tools/`, so this one carries their text, byte for byte from 2fe952b, and puts it back: the gated vanilla
reply, the two replies after it, and the two nodes. The markers they read, `questioned the assassin` and `sahar word`, are
still in `10 House1 Interior.zax` and still set from Montserrat.

Dialogue only, so every save. A rerun is a no-op.

    python tools/build_michel_restore.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR, DASH
from build_shrine_repairs import register

TREE = "Resources/Levels/3 Montaillou/Dialog/BrotherMichel.DialogTree"
REPLIES = 'Requirement=!None\r\nCustom Requirement=CExpressionNot\r\n{\r\nOperand1=CActionExpression\r\n{\r\nAction=CCheckExistenceAction\r\n{\r\nName To Check For=questioned the assassin\r\nDesired Minimum Count=1\r\n}\r\n}\r\n}\r\nReply Text=Do you know who attacked Montserrat and stole the relic?\r\nGo to node ID=140 Dark Forces\r\n\r\nRequirement=!None\r\nCustom Requirement=CActionExpression\r\n{\r\nAction=CCheckExistenceAction\r\n{\r\nName To Check For=sahar word\r\nDesired Minimum Count=1\r\n}\r\n}\r\nReply Text=I did not fight my way out of Montserrat. Their captain sent me north with this. <Show him the ring.>\r\nGo to node ID=142 her word\r\n\r\nRequirement=!None\r\nCustom Requirement=CActionExpression\r\n{\r\nAction=CCheckExistenceAction\r\n{\r\nName To Check For=questioned the assassin\r\nDesired Minimum Count=1\r\n}\r\n}\r\nReply Text=I know who attacked Montserrat. Assassins, out of the East. One of them told me before he died.\r\nGo to node ID=141 out of the east\r\n\r\n'
NODES = ("Node ID=141 out of the east\r\nText=Assassins. Out of the East. <He crosses himself.> Then whoever sent them can reach across the whole of Christendom, and cares nothing for what stands in the way. That is worse than not knowing, young one. Say the word 'East' to no one in this village; the Inquisition hears it and thinks of witchcraft.\r\nShould Have Voiceover=0\r\n\r\nRequirement=!None\r\nReply Text=I have other questions.\r\nGo to node ID=80 Advice\r\n\r\nRequirement=!None\r\nReply Text=I must go. Goodbye.\r\nGo to node ID=10 Goodbye\r\nIcon=Exit Icon\r\nIs Default Reply=1\r\n", "Node ID=142 her word\r\nText=<He does not touch it.> A snake eating its tail. That is older than the Church, young one, and it was old when the Church was young. It says you are his, and the ones who know it will treat you so, until the day he decides otherwise. Take it off before you walk into the Inquisition's sight.\r\nShould Have Voiceover=0\r\n\r\nRequirement=!None\r\nReply Text=I have other questions.\r\nGo to node ID=80 Advice\r\n\r\nRequirement=!None\r\nReply Text=I must go. Goodbye.\r\nGo to node ID=10 Goodbye\r\nIcon=Exit Icon\r\nIs Default Reply=1\r\n")
PLAIN = ("Requirement=!None" + CR + "Reply Text=Do you know who attacked Montserrat and stole the relic?" + CR +
         "Go to node ID=140 Dark Forces" + CR + CR)


def main():
    t = lhbuild.read(TREE)
    if "Node ID=141 out of the east" + CR in t:
        print("michel restore: []")
        return
    assert t.count(PLAIN) == 1 and t.count(CR) == t.count(chr(10))
    t = t.replace(PLAIN, REPLIES)
    assert t.endswith("}" + CR)
    t = t[:-len("}" + CR)].rstrip(CR) + CR + "".join(DASH + CR + n for n in NODES) + "}" + CR
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    register([TREE])
    print("michel restore:", [TREE])


if __name__ == "__main__":
    main()
