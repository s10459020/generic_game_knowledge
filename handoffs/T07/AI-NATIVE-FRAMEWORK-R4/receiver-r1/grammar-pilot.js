// GGK R4 candidate pilot; Node.js, no dependencies. Fixed derived fixtures; no original game files.
const pins=[
  {
    "id": "ports",
    "path": "handoffs/T21/R6-KNOWLEDGE-ADOPTION-R3/receiver-r1/adoption-target-app.json",
    "ref": "8f8232ff49bc4407373c89213d5e1615fb33aba4",
    "blob": "fb3bc4a9fabfb308bc2dfd5b6ea4ff6d36e0e41d"
  },
  {
    "id": "build",
    "path": "handoffs/T21/KNOWLEDGE-TARGET-CONSTRUCTION-R9/receiver-r1/construction-bootstrap-capability.json",
    "ref": "04ec862f9005df069ae822747274e03db8065de0",
    "blob": "0f2de56c5226e4d2025b570d2d206ad9855c7f31"
  },
  {
    "id": "combat",
    "path": "handoffs/T21/COMBAT-ROLE-COVERAGE-R29/receiver-pre-r1/review.json",
    "ref": "48632dbc145627ba4dc65b881c093b10f9ee6ec5",
    "blob": "5a9f2e8db7f112b4a2155796b4b41e99e518bde8"
  },
  {
    "id": "growth",
    "path": "handoffs/T21/PROGRESSION-AWARD-FRONTIER-R31/receiver-pre-r1/review.json",
    "ref": "1768600d4f3d4f1132d1262788aa394174d852e3",
    "blob": "533187d78344af83db6d845b300636c46004cbfe"
  }
];
const facts=[
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#0\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[54,58],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#0",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        54,
        58
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[54,58]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        54,
        58
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#1\",\"in\",\"named\",\"uranium_ore_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[60,65],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#1",
      "in",
      "named",
      "uranium_ore_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        60,
        65
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#2\",\"in\",\"named\",\"titanium_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[67,72],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#2",
      "in",
      "named",
      "titanium_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        67,
        72
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#3\",\"in\",\"named\",\"palladium_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[73,78],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#3",
      "in",
      "named",
      "palladium_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        73,
        78
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#4\",\"in\",\"named\",\"cobalt_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[79,84],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#4",
      "in",
      "named",
      "cobalt_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        79,
        84
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#5\",\"out\",\"named\",\"uranium_ore\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[89,94],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#5",
      "out",
      "named",
      "uranium_ore"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        89,
        94
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#6\",\"out\",\"named\",\"palladium\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[95,100],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#6",
      "out",
      "named",
      "palladium"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        95,
        100
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#7\",\"out\",\"named\",\"titanium\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[101,106],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#7",
      "out",
      "named",
      "titanium"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        101,
        106
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine.ent\",\"selector:entities/buildings/resources/rare_element_mine.ent#8\",\"out\",\"named\",\"cobalt\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine.ent\",\"row\":[107,112],\"digest\":\"700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine.ent",
      "selector:entities/buildings/resources/rare_element_mine.ent#8",
      "out",
      "named",
      "cobalt"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine.ent",
      "row": [
        107,
        112
      ],
      "digest": "700aff84a0fbf9ad7557fb07b1efc07529c2e8811c4d76ba9116b4ddc15d2e1c"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#0\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[49,53],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#0",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        49,
        53
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[49,53]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        49,
        53
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#1\",\"in\",\"named\",\"uranium_ore_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[55,60],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#1",
      "in",
      "named",
      "uranium_ore_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        55,
        60
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#2\",\"in\",\"named\",\"titanium_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[62,67],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#2",
      "in",
      "named",
      "titanium_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        62,
        67
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#3\",\"in\",\"named\",\"palladium_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[68,73],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#3",
      "in",
      "named",
      "palladium_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        68,
        73
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#4\",\"in\",\"named\",\"cobalt_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[74,79],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#4",
      "in",
      "named",
      "cobalt_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        74,
        79
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#5\",\"out\",\"named\",\"uranium_ore\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[84,89],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#5",
      "out",
      "named",
      "uranium_ore"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        84,
        89
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#6\",\"out\",\"named\",\"palladium\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[90,95],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#6",
      "out",
      "named",
      "palladium"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        90,
        95
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#7\",\"out\",\"named\",\"titanium\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[96,101],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#7",
      "out",
      "named",
      "titanium"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        96,
        101
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#8\",\"out\",\"named\",\"cobalt\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_2.ent\",\"row\":[102,107],\"digest\":\"376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_2.ent#8",
      "out",
      "named",
      "cobalt"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_2.ent",
      "row": [
        102,
        107
      ],
      "digest": "376abb10aef61bd1ebab4e2b78c4d6ddba4a8c4e00f92da1ac64ade15ba281b2"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#0\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[49,53],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#0",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        49,
        53
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[49,53]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        49,
        53
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#1\",\"in\",\"named\",\"uranium_ore_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[55,60],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#1",
      "in",
      "named",
      "uranium_ore_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        55,
        60
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#2\",\"in\",\"named\",\"titanium_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[62,67],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#2",
      "in",
      "named",
      "titanium_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        62,
        67
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#3\",\"in\",\"named\",\"palladium_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[68,73],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#3",
      "in",
      "named",
      "palladium_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        68,
        73
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#4\",\"in\",\"named\",\"cobalt_vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[74,79],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#4",
      "in",
      "named",
      "cobalt_vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        74,
        79
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#5\",\"out\",\"named\",\"uranium_ore\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[84,89],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#5",
      "out",
      "named",
      "uranium_ore"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        84,
        89
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#6\",\"out\",\"named\",\"palladium\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[90,95],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#6",
      "out",
      "named",
      "palladium"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        90,
        95
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#7\",\"out\",\"named\",\"titanium\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[96,101],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#7",
      "out",
      "named",
      "titanium"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        96,
        101
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#8\",\"out\",\"named\",\"cobalt\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/rare_element_mine_lvl_3.ent\",\"row\":[102,107],\"digest\":\"4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "selector:entities/buildings/resources/rare_element_mine_lvl_3.ent#8",
      "out",
      "named",
      "cobalt"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/rare_element_mine_lvl_3.ent",
      "row": [
        102,
        107
      ],
      "digest": "4ffb9d20d6ca44de51a03865f721ba36e13a5328bd7347c8831a17e01c05c4be"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_pump.ent\",\"selector:entities/buildings/resources/liquid_pump.ent#0\",\"in\",\"group\",\"vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_pump.ent\",\"row\":[48,54],\"digest\":\"3ab471bf25023f57ecd1546d834282e0fc31b8ae4397ec259107fcec3dfb8226\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_pump.ent",
      "selector:entities/buildings/resources/liquid_pump.ent#0",
      "in",
      "group",
      "vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_pump.ent",
      "row": [
        48,
        54
      ],
      "digest": "3ab471bf25023f57ecd1546d834282e0fc31b8ae4397ec259107fcec3dfb8226"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_pump.ent\",\"selector:entities/buildings/resources/liquid_pump.ent#1\",\"out\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_pump.ent\",\"row\":[59,66],\"digest\":\"3ab471bf25023f57ecd1546d834282e0fc31b8ae4397ec259107fcec3dfb8226\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_pump.ent",
      "selector:entities/buildings/resources/liquid_pump.ent#1",
      "out",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_pump.ent",
      "row": [
        59,
        66
      ],
      "digest": "3ab471bf25023f57ecd1546d834282e0fc31b8ae4397ec259107fcec3dfb8226"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_pump_lvl_2.ent\",\"selector:entities/buildings/resources/liquid_pump_lvl_2.ent#0\",\"in\",\"group\",\"vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_pump_lvl_2.ent\",\"row\":[42,48],\"digest\":\"5d2202bf2bd22102f0e5e37b936ac761158287ce3577464cf1d5e73ddeecca10\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_pump_lvl_2.ent",
      "selector:entities/buildings/resources/liquid_pump_lvl_2.ent#0",
      "in",
      "group",
      "vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_pump_lvl_2.ent",
      "row": [
        42,
        48
      ],
      "digest": "5d2202bf2bd22102f0e5e37b936ac761158287ce3577464cf1d5e73ddeecca10"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_pump_lvl_2.ent\",\"selector:entities/buildings/resources/liquid_pump_lvl_2.ent#1\",\"out\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_pump_lvl_2.ent\",\"row\":[53,60],\"digest\":\"5d2202bf2bd22102f0e5e37b936ac761158287ce3577464cf1d5e73ddeecca10\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_pump_lvl_2.ent",
      "selector:entities/buildings/resources/liquid_pump_lvl_2.ent#1",
      "out",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_pump_lvl_2.ent",
      "row": [
        53,
        60
      ],
      "digest": "5d2202bf2bd22102f0e5e37b936ac761158287ce3577464cf1d5e73ddeecca10"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_pump_lvl_3.ent\",\"selector:entities/buildings/resources/liquid_pump_lvl_3.ent#0\",\"in\",\"group\",\"vein\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_pump_lvl_3.ent\",\"row\":[44,50],\"digest\":\"a9faeb371d36d10d5f8e9f0061623fd50877a51ae281986645915ccb7f09f5ec\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_pump_lvl_3.ent",
      "selector:entities/buildings/resources/liquid_pump_lvl_3.ent#0",
      "in",
      "group",
      "vein"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_pump_lvl_3.ent",
      "row": [
        44,
        50
      ],
      "digest": "a9faeb371d36d10d5f8e9f0061623fd50877a51ae281986645915ccb7f09f5ec"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_pump_lvl_3.ent\",\"selector:entities/buildings/resources/liquid_pump_lvl_3.ent#1\",\"out\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_pump_lvl_3.ent\",\"row\":[55,62],\"digest\":\"a9faeb371d36d10d5f8e9f0061623fd50877a51ae281986645915ccb7f09f5ec\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_pump_lvl_3.ent",
      "selector:entities/buildings/resources/liquid_pump_lvl_3.ent#1",
      "out",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_pump_lvl_3.ent",
      "row": [
        55,
        62
      ],
      "digest": "a9faeb371d36d10d5f8e9f0061623fd50877a51ae281986645915ccb7f09f5ec"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor.ent\",\"selector:entities/buildings/resources/liquid_compressor.ent#0\",\"in\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor.ent\",\"row\":[39,46],\"digest\":\"35fb375793b7969ddaec9f4ac282d8ed325c4a20de9680ec88c75d2a1b63db94\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor.ent",
      "selector:entities/buildings/resources/liquid_compressor.ent#0",
      "in",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor.ent",
      "row": [
        39,
        46
      ],
      "digest": "35fb375793b7969ddaec9f4ac282d8ed325c4a20de9680ec88c75d2a1b63db94"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor.ent\",\"selector:entities/buildings/resources/liquid_compressor.ent#1\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor.ent\",\"row\":[48,52],\"digest\":\"35fb375793b7969ddaec9f4ac282d8ed325c4a20de9680ec88c75d2a1b63db94\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor.ent",
      "selector:entities/buildings/resources/liquid_compressor.ent#1",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor.ent",
      "row": [
        48,
        52
      ],
      "digest": "35fb375793b7969ddaec9f4ac282d8ed325c4a20de9680ec88c75d2a1b63db94"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor.ent\",\"row\":[48,52]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor.ent",
      "row": [
        48,
        52
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor.ent\",\"selector:entities/buildings/resources/liquid_compressor.ent#2\",\"out\",\"group\",\"local_compressed\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor.ent\",\"row\":[57,62],\"digest\":\"35fb375793b7969ddaec9f4ac282d8ed325c4a20de9680ec88c75d2a1b63db94\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor.ent",
      "selector:entities/buildings/resources/liquid_compressor.ent#2",
      "out",
      "group",
      "local_compressed"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor.ent",
      "row": [
        57,
        62
      ],
      "digest": "35fb375793b7969ddaec9f4ac282d8ed325c4a20de9680ec88c75d2a1b63db94"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor_lvl_2.ent\",\"selector:entities/buildings/resources/liquid_compressor_lvl_2.ent#0\",\"in\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor_lvl_2.ent\",\"row\":[43,50],\"digest\":\"72d422092ad6b0536fcd4a069462a4f566dfb2f0434849866dc57c4c86de1c94\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor_lvl_2.ent",
      "selector:entities/buildings/resources/liquid_compressor_lvl_2.ent#0",
      "in",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor_lvl_2.ent",
      "row": [
        43,
        50
      ],
      "digest": "72d422092ad6b0536fcd4a069462a4f566dfb2f0434849866dc57c4c86de1c94"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor_lvl_2.ent\",\"selector:entities/buildings/resources/liquid_compressor_lvl_2.ent#1\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor_lvl_2.ent\",\"row\":[52,56],\"digest\":\"72d422092ad6b0536fcd4a069462a4f566dfb2f0434849866dc57c4c86de1c94\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor_lvl_2.ent",
      "selector:entities/buildings/resources/liquid_compressor_lvl_2.ent#1",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor_lvl_2.ent",
      "row": [
        52,
        56
      ],
      "digest": "72d422092ad6b0536fcd4a069462a4f566dfb2f0434849866dc57c4c86de1c94"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor_lvl_2.ent\",\"row\":[52,56]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor_lvl_2.ent",
      "row": [
        52,
        56
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor_lvl_2.ent\",\"selector:entities/buildings/resources/liquid_compressor_lvl_2.ent#2\",\"out\",\"group\",\"local_compressed\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor_lvl_2.ent\",\"row\":[61,66],\"digest\":\"72d422092ad6b0536fcd4a069462a4f566dfb2f0434849866dc57c4c86de1c94\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor_lvl_2.ent",
      "selector:entities/buildings/resources/liquid_compressor_lvl_2.ent#2",
      "out",
      "group",
      "local_compressed"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor_lvl_2.ent",
      "row": [
        61,
        66
      ],
      "digest": "72d422092ad6b0536fcd4a069462a4f566dfb2f0434849866dc57c4c86de1c94"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor_lvl_3.ent\",\"selector:entities/buildings/resources/liquid_compressor_lvl_3.ent#0\",\"in\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor_lvl_3.ent\",\"row\":[43,50],\"digest\":\"7e9f13ffafcf54f03644cf799b7fa9763abd2313c9799a6cd2d28e0b3b70b7ad\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor_lvl_3.ent",
      "selector:entities/buildings/resources/liquid_compressor_lvl_3.ent#0",
      "in",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor_lvl_3.ent",
      "row": [
        43,
        50
      ],
      "digest": "7e9f13ffafcf54f03644cf799b7fa9763abd2313c9799a6cd2d28e0b3b70b7ad"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor_lvl_3.ent\",\"selector:entities/buildings/resources/liquid_compressor_lvl_3.ent#1\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor_lvl_3.ent\",\"row\":[52,56],\"digest\":\"7e9f13ffafcf54f03644cf799b7fa9763abd2313c9799a6cd2d28e0b3b70b7ad\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor_lvl_3.ent",
      "selector:entities/buildings/resources/liquid_compressor_lvl_3.ent#1",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor_lvl_3.ent",
      "row": [
        52,
        56
      ],
      "digest": "7e9f13ffafcf54f03644cf799b7fa9763abd2313c9799a6cd2d28e0b3b70b7ad"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor_lvl_3.ent\",\"row\":[52,56]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor_lvl_3.ent",
      "row": [
        52,
        56
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_compressor_lvl_3.ent\",\"selector:entities/buildings/resources/liquid_compressor_lvl_3.ent#2\",\"out\",\"group\",\"local_compressed\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_compressor_lvl_3.ent\",\"row\":[61,66],\"digest\":\"7e9f13ffafcf54f03644cf799b7fa9763abd2313c9799a6cd2d28e0b3b70b7ad\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_compressor_lvl_3.ent",
      "selector:entities/buildings/resources/liquid_compressor_lvl_3.ent#2",
      "out",
      "group",
      "local_compressed"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_compressor_lvl_3.ent",
      "row": [
        61,
        66
      ],
      "digest": "7e9f13ffafcf54f03644cf799b7fa9763abd2313c9799a6cd2d28e0b3b70b7ad"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor.ent\",\"selector:entities/buildings/resources/liquid_decompressor.ent#0\",\"in\",\"group\",\"local_compressed\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor.ent\",\"row\":[40,45],\"digest\":\"76638da65cccc1263712b3ec47391253850e8aa3b874d5ed08b8bbee4e8affad\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor.ent",
      "selector:entities/buildings/resources/liquid_decompressor.ent#0",
      "in",
      "group",
      "local_compressed"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor.ent",
      "row": [
        40,
        45
      ],
      "digest": "76638da65cccc1263712b3ec47391253850e8aa3b874d5ed08b8bbee4e8affad"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor.ent\",\"selector:entities/buildings/resources/liquid_decompressor.ent#1\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor.ent\",\"row\":[47,51],\"digest\":\"76638da65cccc1263712b3ec47391253850e8aa3b874d5ed08b8bbee4e8affad\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor.ent",
      "selector:entities/buildings/resources/liquid_decompressor.ent#1",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor.ent",
      "row": [
        47,
        51
      ],
      "digest": "76638da65cccc1263712b3ec47391253850e8aa3b874d5ed08b8bbee4e8affad"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor.ent\",\"row\":[47,51]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor.ent",
      "row": [
        47,
        51
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor.ent\",\"selector:entities/buildings/resources/liquid_decompressor.ent#2\",\"out\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor.ent\",\"row\":[56,63],\"digest\":\"76638da65cccc1263712b3ec47391253850e8aa3b874d5ed08b8bbee4e8affad\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor.ent",
      "selector:entities/buildings/resources/liquid_decompressor.ent#2",
      "out",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor.ent",
      "row": [
        56,
        63
      ],
      "digest": "76638da65cccc1263712b3ec47391253850e8aa3b874d5ed08b8bbee4e8affad"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent#0\",\"in\",\"group\",\"local_compressed\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor_lvl_2.ent\",\"row\":[44,49],\"digest\":\"648f620bfecc32895b8453e608fbbca63c6442d857dda4a94025ce37a196d22d\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent#0",
      "in",
      "group",
      "local_compressed"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor_lvl_2.ent",
      "row": [
        44,
        49
      ],
      "digest": "648f620bfecc32895b8453e608fbbca63c6442d857dda4a94025ce37a196d22d"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent#1\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor_lvl_2.ent\",\"row\":[51,55],\"digest\":\"648f620bfecc32895b8453e608fbbca63c6442d857dda4a94025ce37a196d22d\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent#1",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor_lvl_2.ent",
      "row": [
        51,
        55
      ],
      "digest": "648f620bfecc32895b8453e608fbbca63c6442d857dda4a94025ce37a196d22d"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor_lvl_2.ent\",\"row\":[51,55]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor_lvl_2.ent",
      "row": [
        51,
        55
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent#2\",\"out\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor_lvl_2.ent\",\"row\":[60,67],\"digest\":\"648f620bfecc32895b8453e608fbbca63c6442d857dda4a94025ce37a196d22d\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_2.ent#2",
      "out",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor_lvl_2.ent",
      "row": [
        60,
        67
      ],
      "digest": "648f620bfecc32895b8453e608fbbca63c6442d857dda4a94025ce37a196d22d"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent#0\",\"in\",\"group\",\"local_compressed\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor_lvl_3.ent\",\"row\":[44,49],\"digest\":\"6fd5a263123699d2fc1089cb86cad3427b0320c28ec7961d071c723538df0943\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent#0",
      "in",
      "group",
      "local_compressed"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor_lvl_3.ent",
      "row": [
        44,
        49
      ],
      "digest": "6fd5a263123699d2fc1089cb86cad3427b0320c28ec7961d071c723538df0943"
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent#1\",\"in\",\"named\",\"energy\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor_lvl_3.ent\",\"row\":[51,55],\"digest\":\"6fd5a263123699d2fc1089cb86cad3427b0320c28ec7961d071c723538df0943\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent#1",
      "in",
      "named",
      "energy"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor_lvl_3.ent",
      "row": [
        51,
        55
      ],
      "digest": "6fd5a263123699d2fc1089cb86cad3427b0320c28ec7961d071c723538df0943"
    }
  },
  {
    "id": "f:[\"bridge\",\"rb:780310:22623738:00:bounded-projection\",\"energy\",\"{\\\"scope\\\":\\\"riftbreaker\\\",\\\"id\\\":\\\"riftbreaker:object:resource:energy\\\",\\\"revision\\\":\\\"rb-r3-energy-pilot-3-native-registry\\\"}\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor_lvl_3.ent\",\"row\":[51,55]}]",
    "p": "bridge",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "energy",
      "{\"scope\":\"riftbreaker\",\"id\":\"riftbreaker:object:resource:energy\",\"revision\":\"rb-r3-energy-pilot-3-native-registry\"}"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor_lvl_3.ent",
      "row": [
        51,
        55
      ]
    }
  },
  {
    "id": "f:[\"port\",\"rb:780310:22623738:00:bounded-projection\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent\",\"selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent#2\",\"out\",\"group\",\"local\",{\"pin\":\"ports\",\"member\":\"entities/buildings/resources/liquid_decompressor_lvl_3.ent\",\"row\":[60,66],\"digest\":\"6fd5a263123699d2fc1089cb86cad3427b0320c28ec7961d071c723538df0943\"}]",
    "p": "port",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent",
      "selector:entities/buildings/resources/liquid_decompressor_lvl_3.ent#2",
      "out",
      "group",
      "local"
    ],
    "source": {
      "pin": "ports",
      "member": "entities/buildings/resources/liquid_decompressor_lvl_3.ent",
      "row": [
        60,
        66
      ],
      "digest": "6fd5a263123699d2fc1089cb86cad3427b0320c28ec7961d071c723538df0943"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/energy/wind_turbine\",\"energy\",{\"pin\":\"build\",\"member\":\"entities/buildings/energy/wind_turbine.ent\",\"digest\":\"2b70c34b90202d57afa99f34af2b79b51e132f9af4cbd2cedf1fcbf56b908580\",\"occurrence\":1}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/energy/wind_turbine",
      "energy"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/energy/wind_turbine.ent",
      "digest": "2b70c34b90202d57afa99f34af2b79b51e132f9af4cbd2cedf1fcbf56b908580",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/energy/wind_turbine\",\"construction\",{\"pin\":\"build\",\"member\":\"entities/buildings/energy/wind_turbine.ent\",\"digest\":\"2b70c34b90202d57afa99f34af2b79b51e132f9af4cbd2cedf1fcbf56b908580\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/energy/wind_turbine",
      "construction"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/energy/wind_turbine.ent",
      "digest": "2b70c34b90202d57afa99f34af2b79b51e132f9af4cbd2cedf1fcbf56b908580",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/energy/wind_turbine\",\"conversion\",{\"pin\":\"build\",\"member\":\"entities/buildings/energy/wind_turbine.ent\",\"digest\":\"2b70c34b90202d57afa99f34af2b79b51e132f9af4cbd2cedf1fcbf56b908580\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/energy/wind_turbine",
      "conversion"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/energy/wind_turbine.ent",
      "digest": "2b70c34b90202d57afa99f34af2b79b51e132f9af4cbd2cedf1fcbf56b908580",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/energy/solar_panels\",\"energy\",{\"pin\":\"build\",\"member\":\"entities/buildings/energy/solar_panels.ent\",\"digest\":\"bc7dba57876fa6fb42df5252ce27de68cdc4f72e1509e5727f1e114698af7706\",\"occurrence\":1}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/energy/solar_panels",
      "energy"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/energy/solar_panels.ent",
      "digest": "bc7dba57876fa6fb42df5252ce27de68cdc4f72e1509e5727f1e114698af7706",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/energy/solar_panels\",\"construction\",{\"pin\":\"build\",\"member\":\"entities/buildings/energy/solar_panels.ent\",\"digest\":\"bc7dba57876fa6fb42df5252ce27de68cdc4f72e1509e5727f1e114698af7706\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/energy/solar_panels",
      "construction"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/energy/solar_panels.ent",
      "digest": "bc7dba57876fa6fb42df5252ce27de68cdc4f72e1509e5727f1e114698af7706",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/energy/solar_panels\",\"conversion\",{\"pin\":\"build\",\"member\":\"entities/buildings/energy/solar_panels.ent\",\"digest\":\"bc7dba57876fa6fb42df5252ce27de68cdc4f72e1509e5727f1e114698af7706\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/energy/solar_panels",
      "conversion"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/energy/solar_panels.ent",
      "digest": "bc7dba57876fa6fb42df5252ce27de68cdc4f72e1509e5727f1e114698af7706",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/carbonium_synthesizer\",\"energy\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_synthesizer.ent\",\"digest\":\"972b69f97c0f63cace0de32522a2254ef69e6d551b017aa15428962c50fb9d21\",\"occurrence\":1}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/carbonium_synthesizer",
      "energy"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_synthesizer.ent",
      "digest": "972b69f97c0f63cace0de32522a2254ef69e6d551b017aa15428962c50fb9d21",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/carbonium_synthesizer\",\"carbonium\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_synthesizer.ent\",\"digest\":\"972b69f97c0f63cace0de32522a2254ef69e6d551b017aa15428962c50fb9d21\",\"occurrence\":1}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/carbonium_synthesizer",
      "carbonium"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_synthesizer.ent",
      "digest": "972b69f97c0f63cace0de32522a2254ef69e6d551b017aa15428962c50fb9d21",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/carbonium_synthesizer\",\"construction\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_synthesizer.ent\",\"digest\":\"972b69f97c0f63cace0de32522a2254ef69e6d551b017aa15428962c50fb9d21\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/carbonium_synthesizer",
      "construction"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_synthesizer.ent",
      "digest": "972b69f97c0f63cace0de32522a2254ef69e6d551b017aa15428962c50fb9d21",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/carbonium_synthesizer\",\"conversion\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_synthesizer.ent\",\"digest\":\"972b69f97c0f63cace0de32522a2254ef69e6d551b017aa15428962c50fb9d21\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/carbonium_synthesizer",
      "conversion"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_synthesizer.ent",
      "digest": "972b69f97c0f63cace0de32522a2254ef69e6d551b017aa15428962c50fb9d21",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/ironium_synthesizer\",\"energy\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/ironium_synthesizer.ent\",\"digest\":\"41d71431d7274faa94c6f56dad88bc9fce8ff8968bd3139c11dd96a55f0bcdcb\",\"occurrence\":1}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/ironium_synthesizer",
      "energy"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/ironium_synthesizer.ent",
      "digest": "41d71431d7274faa94c6f56dad88bc9fce8ff8968bd3139c11dd96a55f0bcdcb",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/ironium_synthesizer\",\"steel\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/ironium_synthesizer.ent\",\"digest\":\"41d71431d7274faa94c6f56dad88bc9fce8ff8968bd3139c11dd96a55f0bcdcb\",\"occurrence\":1}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/ironium_synthesizer",
      "steel"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/ironium_synthesizer.ent",
      "digest": "41d71431d7274faa94c6f56dad88bc9fce8ff8968bd3139c11dd96a55f0bcdcb",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/ironium_synthesizer\",\"construction\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/ironium_synthesizer.ent\",\"digest\":\"41d71431d7274faa94c6f56dad88bc9fce8ff8968bd3139c11dd96a55f0bcdcb\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/ironium_synthesizer",
      "construction"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/ironium_synthesizer.ent",
      "digest": "41d71431d7274faa94c6f56dad88bc9fce8ff8968bd3139c11dd96a55f0bcdcb",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/ironium_synthesizer\",\"conversion\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/ironium_synthesizer.ent\",\"digest\":\"41d71431d7274faa94c6f56dad88bc9fce8ff8968bd3139c11dd96a55f0bcdcb\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/ironium_synthesizer",
      "conversion"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/ironium_synthesizer.ent",
      "digest": "41d71431d7274faa94c6f56dad88bc9fce8ff8968bd3139c11dd96a55f0bcdcb",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/steel_factory\",\"energy\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/steel_factory.ent\",\"digest\":\"4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876\",\"occurrence\":1}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/steel_factory",
      "energy"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/steel_factory.ent",
      "digest": "4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/steel_factory\",\"iron_vein\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/steel_factory.ent\",\"digest\":\"4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876\",\"occurrence\":1}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/steel_factory",
      "iron_vein"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/steel_factory.ent",
      "digest": "4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/steel_factory\",\"steel\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/steel_factory.ent\",\"digest\":\"4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876\",\"occurrence\":1}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/steel_factory",
      "steel"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/steel_factory.ent",
      "digest": "4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/steel_factory\",\"construction\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/steel_factory.ent\",\"digest\":\"4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/steel_factory",
      "construction"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/steel_factory.ent",
      "digest": "4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/steel_factory\",\"conversion\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/steel_factory.ent\",\"digest\":\"4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/steel_factory",
      "conversion"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/steel_factory.ent",
      "digest": "4ccacd44154f011b3d9a0fc2e0d299cc80a135d386ff23bb289bdbae5d1cb876",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"intent\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/steel_factory\",\"effective\",{\"scenario\":\"selected Guide target\"}]",
    "p": "intent",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/steel_factory",
      "effective"
    ],
    "source": {
      "scenario": "selected Guide target"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/carbonium_factory\",\"energy\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_factory.ent\",\"digest\":\"d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b\",\"occurrence\":1}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/carbonium_factory",
      "energy"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_factory.ent",
      "digest": "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/carbonium_factory\",\"carbon_vein\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_factory.ent\",\"digest\":\"d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b\",\"occurrence\":1}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/carbonium_factory",
      "carbon_vein"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_factory.ent",
      "digest": "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/resources/carbonium_factory\",\"carbonium\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_factory.ent\",\"digest\":\"d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b\",\"occurrence\":1}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/resources/carbonium_factory",
      "carbonium"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_factory.ent",
      "digest": "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/carbonium_factory\",\"construction\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_factory.ent\",\"digest\":\"d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/carbonium_factory",
      "construction"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_factory.ent",
      "digest": "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/carbonium_factory\",\"conversion\",{\"pin\":\"build\",\"member\":\"entities/buildings/resources/carbonium_factory.ent\",\"digest\":\"d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/carbonium_factory",
      "conversion"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/resources/carbonium_factory.ent",
      "digest": "d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"intent\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/resources/carbonium_factory\",\"effective\",{\"scenario\":\"selected Guide target\"}]",
    "p": "intent",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/resources/carbonium_factory",
      "effective"
    ],
    "source": {
      "scenario": "selected Guide target"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"resource\",\"selector:buildings/main/headquarters\",\"energy\",{\"pin\":\"build\",\"member\":\"entities/buildings/main/headquarters.ent\",\"digest\":\"c4fefc517d05d21751153d042c087be67001880b6b997726ada09943d47e80e7\",\"occurrence\":1}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "resource",
      "selector:buildings/main/headquarters",
      "energy"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/main/headquarters.ent",
      "digest": "c4fefc517d05d21751153d042c087be67001880b6b997726ada09943d47e80e7",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/main/headquarters\",\"construction\",{\"pin\":\"build\",\"member\":\"entities/buildings/main/headquarters.ent\",\"digest\":\"c4fefc517d05d21751153d042c087be67001880b6b997726ada09943d47e80e7\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/main/headquarters",
      "construction"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/main/headquarters.ent",
      "digest": "c4fefc517d05d21751153d042c087be67001880b6b997726ada09943d47e80e7",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"behaviorSeed\",\"rb:780310:22623738:00:bounded-projection\",\"selector:buildings/main/headquarters\",\"conversion\",{\"pin\":\"build\",\"member\":\"entities/buildings/main/headquarters.ent\",\"digest\":\"c4fefc517d05d21751153d042c087be67001880b6b997726ada09943d47e80e7\",\"occurrence\":1}]",
    "p": "behaviorSeed",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "selector:buildings/main/headquarters",
      "conversion"
    ],
    "source": {
      "pin": "build",
      "member": "entities/buildings/main/headquarters.ent",
      "digest": "c4fefc517d05d21751153d042c087be67001880b6b997726ada09943d47e80e7",
      "occurrence": 1
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/acid_spitter_item\",\"acid\",{\"pin\":\"combat\",\"line\":9081,\"key\":\"items/weapons/acid_spitter_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/acid_spitter_item",
      "acid"
    ],
    "source": {
      "pin": "combat",
      "line": 9081,
      "key": "items/weapons/acid_spitter_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/corrosive_gun_item\",\"acid\",{\"pin\":\"combat\",\"line\":13842,\"key\":\"items/weapons/corrosive_gun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/corrosive_gun_item",
      "acid"
    ],
    "source": {
      "pin": "combat",
      "line": 13842,
      "key": "items/weapons/corrosive_gun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/floating_mines_acid_item\",\"acid\",{\"pin\":\"combat\",\"line\":18792,\"key\":\"items/weapons/floating_mines_acid_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/floating_mines_acid_item",
      "acid"
    ],
    "source": {
      "pin": "combat",
      "line": 18792,
      "key": "items/weapons/floating_mines_acid_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/aa_missile_launcher_item\",\"area\",{\"pin\":\"combat\",\"line\":7642,\"key\":\"items/weapons/aa_missile_launcher_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/aa_missile_launcher_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 7642,
      "key": "items/weapons/aa_missile_launcher_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/atom_bomb_item\",\"area\",{\"pin\":\"combat\",\"line\":9748,\"key\":\"items/weapons/atom_bomb_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/atom_bomb_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 9748,
      "key": "items/weapons/atom_bomb_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/floating_mines_item\",\"area\",{\"pin\":\"combat\",\"line\":21004,\"key\":\"items/weapons/floating_mines_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/floating_mines_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 21004,
      "key": "items/weapons/floating_mines_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/grenade_launcher_item\",\"area\",{\"pin\":\"combat\",\"line\":21575,\"key\":\"items/weapons/grenade_launcher_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/grenade_launcher_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 21575,
      "key": "items/weapons/grenade_launcher_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/hammer_item\",\"area\",{\"pin\":\"combat\",\"line\":22114,\"key\":\"items/weapons/hammer_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/hammer_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 22114,
      "key": "items/weapons/hammer_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/insect_gun_item\",\"area\",{\"pin\":\"combat\",\"line\":23504,\"key\":\"items/weapons/insect_gun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/insect_gun_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 23504,
      "key": "items/weapons/insect_gun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/pickaxe_item\",\"area\",{\"pin\":\"combat\",\"line\":27741,\"key\":\"items/weapons/pickaxe_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/pickaxe_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 27741,
      "key": "items/weapons/pickaxe_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/rocket_launcher_item\",\"area\",{\"pin\":\"combat\",\"line\":30527,\"key\":\"items/weapons/rocket_launcher_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/rocket_launcher_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 30527,
      "key": "items/weapons/rocket_launcher_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/swarm_missiles_item\",\"area\",{\"pin\":\"combat\",\"line\":35880,\"key\":\"items/weapons/swarm_missiles_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/swarm_missiles_item",
      "area"
    ],
    "source": {
      "pin": "combat",
      "line": 35880,
      "key": "items/weapons/swarm_missiles_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/cryo_spitter_item\",\"cryo\",{\"pin\":\"combat\",\"line\":14503,\"key\":\"items/weapons/cryo_spitter_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/cryo_spitter_item",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "line": 14503,
      "key": "items/weapons/cryo_spitter_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/cryogenic_atomizer_item\",\"cryo\",{\"pin\":\"combat\",\"line\":14988,\"key\":\"items/weapons/cryogenic_atomizer_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/cryogenic_atomizer_item",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "line": 14988,
      "key": "items/weapons/cryogenic_atomizer_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/crystal_gun_item\",\"cryo\",{\"pin\":\"combat\",\"line\":15541,\"key\":\"items/weapons/crystal_gun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/crystal_gun_item",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "line": 15541,
      "key": "items/weapons/crystal_gun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/floating_mines_cryo_item\",\"cryo\",{\"pin\":\"combat\",\"line\":19485,\"key\":\"items/weapons/floating_mines_cryo_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/floating_mines_cryo_item",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "line": 19485,
      "key": "items/weapons/floating_mines_cryo_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/mortar_item\",\"cryo\",{\"pin\":\"combat\",\"line\":27184,\"key\":\"items/weapons/mortar_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/mortar_item",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "line": 27184,
      "key": "items/weapons/mortar_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/spear_item\",\"cryo\",{\"pin\":\"combat\",\"line\":35271,\"key\":\"items/weapons/spear_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/spear_item",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "line": 35271,
      "key": "items/weapons/spear_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/aa_plasma_gun_item\",\"energy\",{\"pin\":\"combat\",\"line\":8418,\"key\":\"items/weapons/aa_plasma_gun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/aa_plasma_gun_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 8418,
      "key": "items/weapons/aa_plasma_gun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/blaster_item\",\"energy\",{\"pin\":\"combat\",\"line\":10681,\"key\":\"items/weapons/blaster_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/blaster_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 10681,
      "key": "items/weapons/blaster_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/charged_bomb_item\",\"energy\",{\"pin\":\"combat\",\"line\":13183,\"key\":\"items/weapons/charged_bomb_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/charged_bomb_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 13183,
      "key": "items/weapons/charged_bomb_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/heavy_plasma_item\",\"energy\",{\"pin\":\"combat\",\"line\":22741,\"key\":\"items/weapons/heavy_plasma_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/heavy_plasma_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 22741,
      "key": "items/weapons/heavy_plasma_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/laser_item\",\"energy\",{\"pin\":\"combat\",\"line\":24137,\"key\":\"items/weapons/laser_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/laser_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 24137,
      "key": "items/weapons/laser_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/laser_sword_item\",\"energy\",{\"pin\":\"combat\",\"line\":24614,\"key\":\"items/weapons/laser_sword_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/laser_sword_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 24614,
      "key": "items/weapons/laser_sword_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/lightning_gun_item\",\"energy\",{\"pin\":\"combat\",\"line\":25860,\"key\":\"items/weapons/lightning_gun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/lightning_gun_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 25860,
      "key": "items/weapons/lightning_gun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/plasma_gun_item\",\"energy\",{\"pin\":\"combat\",\"line\":28383,\"key\":\"items/weapons/plasma_gun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/plasma_gun_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 28383,
      "key": "items/weapons/plasma_gun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/power_fist_item\",\"energy\",{\"pin\":\"combat\",\"line\":29107,\"key\":\"items/weapons/power_fist_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/power_fist_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 29107,
      "key": "items/weapons/power_fist_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/railgun_item\",\"energy\",{\"pin\":\"combat\",\"line\":29686,\"key\":\"items/weapons/railgun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/railgun_item",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "line": 29686,
      "key": "items/weapons/railgun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/fire_spitter_item\",\"fire\",{\"pin\":\"combat\",\"line\":17216,\"key\":\"items/weapons/fire_spitter_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/fire_spitter_item",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "line": 17216,
      "key": "items/weapons/fire_spitter_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/flame_blade_item\",\"fire\",{\"pin\":\"combat\",\"line\":17749,\"key\":\"items/weapons/flame_blade_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/flame_blade_item",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "line": 17749,
      "key": "items/weapons/flame_blade_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/flamer_item\",\"fire\",{\"pin\":\"combat\",\"line\":18307,\"key\":\"items/weapons/flamer_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/flamer_item",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "line": 18307,
      "key": "items/weapons/flamer_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/floating_mines_incendiary_item\",\"fire\",{\"pin\":\"combat\",\"line\":20731,\"key\":\"items/weapons/floating_mines_incendiary_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/floating_mines_incendiary_item",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "line": 20731,
      "key": "items/weapons/floating_mines_incendiary_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/lava_gun_item\",\"fire\",{\"pin\":\"combat\",\"line\":25239,\"key\":\"items/weapons/lava_gun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/lava_gun_item",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "line": 25239,
      "key": "items/weapons/lava_gun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/bouncing_blades_item\",\"physical\",{\"pin\":\"combat\",\"line\":11451,\"key\":\"items/weapons/bouncing_blades_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/bouncing_blades_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 11451,
      "key": "items/weapons/bouncing_blades_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/burst_rifle_item\",\"physical\",{\"pin\":\"combat\",\"line\":12187,\"key\":\"items/weapons/burst_rifle_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/burst_rifle_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 12187,
      "key": "items/weapons/burst_rifle_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/chainsaw_item\",\"physical\",{\"pin\":\"combat\",\"line\":12704,\"key\":\"items/weapons/chainsaw_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/chainsaw_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 12704,
      "key": "items/weapons/chainsaw_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/floating_mines_gravity_item\",\"physical\",{\"pin\":\"combat\",\"line\":20178,\"key\":\"items/weapons/floating_mines_gravity_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/floating_mines_gravity_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 20178,
      "key": "items/weapons/floating_mines_gravity_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/minigun_item\",\"physical\",{\"pin\":\"combat\",\"line\":26483,\"key\":\"items/weapons/minigun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/minigun_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 26483,
      "key": "items/weapons/minigun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/root_gun_item\",\"physical\",{\"pin\":\"combat\",\"line\":31208,\"key\":\"items/weapons/root_gun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/root_gun_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 31208,
      "key": "items/weapons/root_gun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/semi_auto_item\",\"physical\",{\"pin\":\"combat\",\"line\":31869,\"key\":\"items/weapons/semi_auto_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/semi_auto_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 31869,
      "key": "items/weapons/semi_auto_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/shotgun_item\",\"physical\",{\"pin\":\"combat\",\"line\":32570,\"key\":\"items/weapons/shotgun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/shotgun_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 32570,
      "key": "items/weapons/shotgun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/small_machinegun_item\",\"physical\",{\"pin\":\"combat\",\"line\":33402,\"key\":\"items/weapons/small_machinegun_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/small_machinegun_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 33402,
      "key": "items/weapons/small_machinegun_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/sniper_rifle_item\",\"physical\",{\"pin\":\"combat\",\"line\":34169,\"key\":\"items/weapons/sniper_rifle_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/sniper_rifle_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 34169,
      "key": "items/weapons/sniper_rifle_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/sonic_fist_item\",\"physical\",{\"pin\":\"combat\",\"line\":34792,\"key\":\"items/weapons/sonic_fist_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/sonic_fist_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 34792,
      "key": "items/weapons/sonic_fist_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/sword_item\",\"physical\",{\"pin\":\"combat\",\"line\":36564,\"key\":\"items/weapons/sword_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/sword_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 36564,
      "key": "items/weapons/sword_item"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:items/weapons/trident_item\",\"physical\",{\"pin\":\"combat\",\"line\":37021,\"key\":\"items/weapons/trident_item\"}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:items/weapons/trident_item",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "line": 37021,
      "key": "items/weapons/trident_item"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_cryo\",\"acid\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_cryo.ent\",\"digest\":\"6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_cryo",
      "acid"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_cryo.ent",
      "digest": "6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_cryo\",\"area\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_cryo.ent\",\"digest\":\"6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_cryo",
      "area"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_cryo.ent",
      "digest": "6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_cryo\",\"cryo\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_cryo.ent\",\"digest\":\"6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_cryo",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_cryo.ent",
      "digest": "6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_cryo\",\"energy\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_cryo.ent\",\"digest\":\"6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_cryo",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_cryo.ent",
      "digest": "6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_cryo\",\"fire\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_cryo.ent\",\"digest\":\"6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_cryo",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_cryo.ent",
      "digest": "6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_cryo\",\"physical\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_cryo.ent\",\"digest\":\"6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_cryo",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_cryo.ent",
      "digest": "6105092494d55dab34449124acc2d0802aea23af5e17b3af0ae2d4a7d87dfd1c"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_acid\",\"acid\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_acid.ent\",\"digest\":\"3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_acid",
      "acid"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_acid.ent",
      "digest": "3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_acid\",\"area\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_acid.ent\",\"digest\":\"3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_acid",
      "area"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_acid.ent",
      "digest": "3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_acid\",\"cryo\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_acid.ent\",\"digest\":\"3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_acid",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_acid.ent",
      "digest": "3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_acid\",\"energy\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_acid.ent\",\"digest\":\"3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_acid",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_acid.ent",
      "digest": "3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_acid\",\"fire\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_acid.ent\",\"digest\":\"3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_acid",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_acid.ent",
      "digest": "3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_acid\",\"physical\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_acid.ent\",\"digest\":\"3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_acid",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_acid.ent",
      "digest": "3fd63428104d7c83a277d736d931f71f8ccb256af0d2d374ecdffe291981e69b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_energy\",\"acid\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_energy.ent\",\"digest\":\"cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_energy",
      "acid"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_energy.ent",
      "digest": "cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_energy\",\"area\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_energy.ent\",\"digest\":\"cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_energy",
      "area"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_energy.ent",
      "digest": "cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_energy\",\"cryo\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_energy.ent\",\"digest\":\"cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_energy",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_energy.ent",
      "digest": "cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_energy\",\"energy\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_energy.ent\",\"digest\":\"cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_energy",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_energy.ent",
      "digest": "cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_energy\",\"fire\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_energy.ent\",\"digest\":\"cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_energy",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_energy.ent",
      "digest": "cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_energy\",\"physical\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_energy.ent\",\"digest\":\"cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_energy",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_energy.ent",
      "digest": "cb01a3a0623d2b705a32543c54d6e73f271a9b2633d212add932bd82ef815a16"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_physical\",\"acid\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_physical.ent\",\"digest\":\"54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_physical",
      "acid"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_physical.ent",
      "digest": "54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_physical\",\"area\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_physical.ent\",\"digest\":\"54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_physical",
      "area"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_physical.ent",
      "digest": "54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_physical\",\"cryo\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_physical.ent\",\"digest\":\"54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_physical",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_physical.ent",
      "digest": "54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_physical\",\"energy\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_physical.ent\",\"digest\":\"54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_physical",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_physical.ent",
      "digest": "54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_physical\",\"fire\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_physical.ent\",\"digest\":\"54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_physical",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_physical.ent",
      "digest": "54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_physical\",\"physical\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_physical.ent\",\"digest\":\"54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_physical",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_physical.ent",
      "digest": "54c6b16960b171cb2b9cf69e2a2073b26319dd8587c6158b961c0061bc119be2"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_fire\",\"acid\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_fire.ent\",\"digest\":\"173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_fire",
      "acid"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_fire.ent",
      "digest": "173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_fire\",\"area\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_fire.ent\",\"digest\":\"173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_fire",
      "area"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_fire.ent",
      "digest": "173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_fire\",\"cryo\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_fire.ent\",\"digest\":\"173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_fire",
      "cryo"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_fire.ent",
      "digest": "173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_fire\",\"energy\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_fire.ent\",\"digest\":\"173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_fire",
      "energy"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_fire.ent",
      "digest": "173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_fire\",\"fire\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_fire.ent\",\"digest\":\"173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_fire",
      "fire"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_fire.ent",
      "digest": "173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"damage-type\",\"selector:units/ground/phirian_boss_fire\",\"physical\",{\"pin\":\"combat\",\"member\":\"entities/units/ground/phirian_boss_fire.ent\",\"digest\":\"173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "damage-type",
      "selector:units/ground/phirian_boss_fire",
      "physical"
    ],
    "source": {
      "pin": "combat",
      "member": "entities/units/ground/phirian_boss_fire.ent",
      "digest": "173cae8ec94ecbc1450815e1bd03dd549033c6e0979cd8579df4065d6bd86451"
    }
  },
  {
    "id": "f:[\"offer\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:communications_hub\",\"weapon_mod\",{\"pin\":\"growth\",\"scriptRef\":\"riftbreaker:r20:observation:lua-buildings-main-communications-hub-lua\",\"lines\":[16,30]}]",
    "p": "offer",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:communications_hub",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "scriptRef": "riftbreaker:r20:observation:lua-buildings-main-communications-hub-lua",
      "lines": [
        16,
        30
      ]
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_per_shot_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_per_shot.ent\",\"digest\":\"bcb66d6e74015236fb121c59c8eb227891529d96e7da2ebd30ee0e55c034a933\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_per_shot_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_per_shot.ent",
      "digest": "bcb66d6e74015236fb121c59c8eb227891529d96e7da2ebd30ee0e55c034a933"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_per_shot_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_per_shot.ent\",\"digest\":\"bcb66d6e74015236fb121c59c8eb227891529d96e7da2ebd30ee0e55c034a933\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_per_shot_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_per_shot.ent",
      "digest": "bcb66d6e74015236fb121c59c8eb227891529d96e7da2ebd30ee0e55c034a933"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_per_shot_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_per_shot.ent\",\"digest\":\"bcb66d6e74015236fb121c59c8eb227891529d96e7da2ebd30ee0e55c034a933\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_per_shot_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_per_shot.ent",
      "digest": "bcb66d6e74015236fb121c59c8eb227891529d96e7da2ebd30ee0e55c034a933"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_per_shot_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_per_shot.ent\",\"digest\":\"bcb66d6e74015236fb121c59c8eb227891529d96e7da2ebd30ee0e55c034a933\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_per_shot_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_per_shot.ent",
      "digest": "bcb66d6e74015236fb121c59c8eb227891529d96e7da2ebd30ee0e55c034a933"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_stun_chance_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_stun_chance.ent\",\"digest\":\"de8ffe6b4dfa08437e0c2332e90095de14d01f22d0bb1912df1359628b86119d\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_stun_chance_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_stun_chance.ent",
      "digest": "de8ffe6b4dfa08437e0c2332e90095de14d01f22d0bb1912df1359628b86119d"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_stun_chance_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_stun_chance.ent\",\"digest\":\"de8ffe6b4dfa08437e0c2332e90095de14d01f22d0bb1912df1359628b86119d\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_stun_chance_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_stun_chance.ent",
      "digest": "de8ffe6b4dfa08437e0c2332e90095de14d01f22d0bb1912df1359628b86119d"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_stun_chance_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_stun_chance.ent\",\"digest\":\"de8ffe6b4dfa08437e0c2332e90095de14d01f22d0bb1912df1359628b86119d\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_stun_chance_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_stun_chance.ent",
      "digest": "de8ffe6b4dfa08437e0c2332e90095de14d01f22d0bb1912df1359628b86119d"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_stun_chance_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_stun_chance.ent\",\"digest\":\"de8ffe6b4dfa08437e0c2332e90095de14d01f22d0bb1912df1359628b86119d\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_stun_chance_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_stun_chance.ent",
      "digest": "de8ffe6b4dfa08437e0c2332e90095de14d01f22d0bb1912df1359628b86119d"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_cost_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_cost.ent\",\"digest\":\"8bf688e7539589d29ac7db34420af36772858c137df23ed207479b31c57fd939\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_cost_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_cost.ent",
      "digest": "8bf688e7539589d29ac7db34420af36772858c137df23ed207479b31c57fd939"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_cost_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_cost.ent\",\"digest\":\"8bf688e7539589d29ac7db34420af36772858c137df23ed207479b31c57fd939\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_cost_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_cost.ent",
      "digest": "8bf688e7539589d29ac7db34420af36772858c137df23ed207479b31c57fd939"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_cost_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_cost.ent\",\"digest\":\"8bf688e7539589d29ac7db34420af36772858c137df23ed207479b31c57fd939\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_cost_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_cost.ent",
      "digest": "8bf688e7539589d29ac7db34420af36772858c137df23ed207479b31c57fd939"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_cost_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_cost.ent\",\"digest\":\"8bf688e7539589d29ac7db34420af36772858c137df23ed207479b31c57fd939\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_cost_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_cost.ent",
      "digest": "8bf688e7539589d29ac7db34420af36772858c137df23ed207479b31c57fd939"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_range_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_range.ent\",\"digest\":\"91f6517a27016a1b95e0017d18f291b262ea4cfbbcabfdf9785df4c628807dae\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_range_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_range.ent",
      "digest": "91f6517a27016a1b95e0017d18f291b262ea4cfbbcabfdf9785df4c628807dae"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_range_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_range.ent\",\"digest\":\"91f6517a27016a1b95e0017d18f291b262ea4cfbbcabfdf9785df4c628807dae\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_range_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_range.ent",
      "digest": "91f6517a27016a1b95e0017d18f291b262ea4cfbbcabfdf9785df4c628807dae"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_range_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_range.ent\",\"digest\":\"91f6517a27016a1b95e0017d18f291b262ea4cfbbcabfdf9785df4c628807dae\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_range_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_range.ent",
      "digest": "91f6517a27016a1b95e0017d18f291b262ea4cfbbcabfdf9785df4c628807dae"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_range_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_range.ent\",\"digest\":\"91f6517a27016a1b95e0017d18f291b262ea4cfbbcabfdf9785df4c628807dae\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_range_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_range.ent",
      "digest": "91f6517a27016a1b95e0017d18f291b262ea4cfbbcabfdf9785df4c628807dae"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_homing_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_homing.ent\",\"digest\":\"ed522438beb6e67bb454c729720b6bcbe0b19a8dfca166f0bde746c1c8d86bdf\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_homing_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_homing.ent",
      "digest": "ed522438beb6e67bb454c729720b6bcbe0b19a8dfca166f0bde746c1c8d86bdf"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_homing_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_homing.ent\",\"digest\":\"ed522438beb6e67bb454c729720b6bcbe0b19a8dfca166f0bde746c1c8d86bdf\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_homing_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_homing.ent",
      "digest": "ed522438beb6e67bb454c729720b6bcbe0b19a8dfca166f0bde746c1c8d86bdf"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_homing_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_homing.ent\",\"digest\":\"ed522438beb6e67bb454c729720b6bcbe0b19a8dfca166f0bde746c1c8d86bdf\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_homing_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_homing.ent",
      "digest": "ed522438beb6e67bb454c729720b6bcbe0b19a8dfca166f0bde746c1c8d86bdf"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_homing_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_homing.ent\",\"digest\":\"ed522438beb6e67bb454c729720b6bcbe0b19a8dfca166f0bde746c1c8d86bdf\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_homing_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_homing.ent",
      "digest": "ed522438beb6e67bb454c729720b6bcbe0b19a8dfca166f0bde746c1c8d86bdf"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_spread_sub_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_spread_sub.ent\",\"digest\":\"88830079cd0c18b7b6e7ad4e4c62527590b3d2bf464dfbce50431344de4f0547\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_spread_sub_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_spread_sub.ent",
      "digest": "88830079cd0c18b7b6e7ad4e4c62527590b3d2bf464dfbce50431344de4f0547"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_spread_sub_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_spread_sub.ent\",\"digest\":\"88830079cd0c18b7b6e7ad4e4c62527590b3d2bf464dfbce50431344de4f0547\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_spread_sub_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_spread_sub.ent",
      "digest": "88830079cd0c18b7b6e7ad4e4c62527590b3d2bf464dfbce50431344de4f0547"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_spread_sub_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_spread_sub.ent\",\"digest\":\"88830079cd0c18b7b6e7ad4e4c62527590b3d2bf464dfbce50431344de4f0547\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_spread_sub_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_spread_sub.ent",
      "digest": "88830079cd0c18b7b6e7ad4e4c62527590b3d2bf464dfbce50431344de4f0547"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_spread_sub_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_spread_sub.ent\",\"digest\":\"88830079cd0c18b7b6e7ad4e4c62527590b3d2bf464dfbce50431344de4f0547\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_spread_sub_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_spread_sub.ent",
      "digest": "88830079cd0c18b7b6e7ad4e4c62527590b3d2bf464dfbce50431344de4f0547"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_penetration_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage_penetration.ent\",\"digest\":\"dc540e19c71643d6fc68f267f66e0e34670ed1a56e7489fe6ed073a8145a5688\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_penetration_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage_penetration.ent",
      "digest": "dc540e19c71643d6fc68f267f66e0e34670ed1a56e7489fe6ed073a8145a5688"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_penetration_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage_penetration.ent\",\"digest\":\"dc540e19c71643d6fc68f267f66e0e34670ed1a56e7489fe6ed073a8145a5688\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_penetration_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage_penetration.ent",
      "digest": "dc540e19c71643d6fc68f267f66e0e34670ed1a56e7489fe6ed073a8145a5688"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_penetration_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage_penetration.ent\",\"digest\":\"dc540e19c71643d6fc68f267f66e0e34670ed1a56e7489fe6ed073a8145a5688\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_penetration_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage_penetration.ent",
      "digest": "dc540e19c71643d6fc68f267f66e0e34670ed1a56e7489fe6ed073a8145a5688"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_penetration_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage_penetration.ent\",\"digest\":\"dc540e19c71643d6fc68f267f66e0e34670ed1a56e7489fe6ed073a8145a5688\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_penetration_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage_penetration.ent",
      "digest": "dc540e19c71643d6fc68f267f66e0e34670ed1a56e7489fe6ed073a8145a5688"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_per_burst_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_per_burst.ent\",\"digest\":\"be2059c631a101b4762817d228b5d04a07581419857c85243665df38477e4a99\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_per_burst_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_per_burst.ent",
      "digest": "be2059c631a101b4762817d228b5d04a07581419857c85243665df38477e4a99"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_per_burst_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_per_burst.ent\",\"digest\":\"be2059c631a101b4762817d228b5d04a07581419857c85243665df38477e4a99\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_per_burst_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_per_burst.ent",
      "digest": "be2059c631a101b4762817d228b5d04a07581419857c85243665df38477e4a99"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_per_burst_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_per_burst.ent\",\"digest\":\"be2059c631a101b4762817d228b5d04a07581419857c85243665df38477e4a99\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_per_burst_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_per_burst.ent",
      "digest": "be2059c631a101b4762817d228b5d04a07581419857c85243665df38477e4a99"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_per_burst_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_per_burst.ent\",\"digest\":\"be2059c631a101b4762817d228b5d04a07581419857c85243665df38477e4a99\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_per_burst_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_per_burst.ent",
      "digest": "be2059c631a101b4762817d228b5d04a07581419857c85243665df38477e4a99"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage.ent\",\"digest\":\"c619266b76367016d90aeb02ebc45b033d746e113f82547754a7ffaa1630d46b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage.ent",
      "digest": "c619266b76367016d90aeb02ebc45b033d746e113f82547754a7ffaa1630d46b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage.ent\",\"digest\":\"c619266b76367016d90aeb02ebc45b033d746e113f82547754a7ffaa1630d46b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage.ent",
      "digest": "c619266b76367016d90aeb02ebc45b033d746e113f82547754a7ffaa1630d46b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage.ent\",\"digest\":\"c619266b76367016d90aeb02ebc45b033d746e113f82547754a7ffaa1630d46b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage.ent",
      "digest": "c619266b76367016d90aeb02ebc45b033d746e113f82547754a7ffaa1630d46b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage.ent\",\"digest\":\"c619266b76367016d90aeb02ebc45b033d746e113f82547754a7ffaa1630d46b\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage.ent",
      "digest": "c619266b76367016d90aeb02ebc45b033d746e113f82547754a7ffaa1630d46b"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_cluster_projectiles_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_cluster_projectiles.ent\",\"digest\":\"b6f0b7baf5053c4b76f2d1d3ddc81e8a8cae4286ea094edfd928230b74df0168\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_cluster_projectiles_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_cluster_projectiles.ent",
      "digest": "b6f0b7baf5053c4b76f2d1d3ddc81e8a8cae4286ea094edfd928230b74df0168"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_cluster_projectiles_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_cluster_projectiles.ent\",\"digest\":\"b6f0b7baf5053c4b76f2d1d3ddc81e8a8cae4286ea094edfd928230b74df0168\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_cluster_projectiles_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_cluster_projectiles.ent",
      "digest": "b6f0b7baf5053c4b76f2d1d3ddc81e8a8cae4286ea094edfd928230b74df0168"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_cluster_projectiles_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_cluster_projectiles.ent\",\"digest\":\"b6f0b7baf5053c4b76f2d1d3ddc81e8a8cae4286ea094edfd928230b74df0168\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_cluster_projectiles_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_cluster_projectiles.ent",
      "digest": "b6f0b7baf5053c4b76f2d1d3ddc81e8a8cae4286ea094edfd928230b74df0168"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_cluster_projectiles_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_cluster_projectiles.ent\",\"digest\":\"b6f0b7baf5053c4b76f2d1d3ddc81e8a8cae4286ea094edfd928230b74df0168\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_cluster_projectiles_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_cluster_projectiles.ent",
      "digest": "b6f0b7baf5053c4b76f2d1d3ddc81e8a8cae4286ea094edfd928230b74df0168"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_spread_add_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_spread_add.ent\",\"digest\":\"4509fc0730b07b1a6ac22fc1a34966a22eedbfcbfcffaef64146545588c714ee\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_spread_add_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_spread_add.ent",
      "digest": "4509fc0730b07b1a6ac22fc1a34966a22eedbfcbfcffaef64146545588c714ee"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_spread_add_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_spread_add.ent\",\"digest\":\"4509fc0730b07b1a6ac22fc1a34966a22eedbfcbfcffaef64146545588c714ee\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_spread_add_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_spread_add.ent",
      "digest": "4509fc0730b07b1a6ac22fc1a34966a22eedbfcbfcffaef64146545588c714ee"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_spread_add_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_spread_add.ent\",\"digest\":\"4509fc0730b07b1a6ac22fc1a34966a22eedbfcbfcffaef64146545588c714ee\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_spread_add_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_spread_add.ent",
      "digest": "4509fc0730b07b1a6ac22fc1a34966a22eedbfcbfcffaef64146545588c714ee"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_ammo_spread_add_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_ammo_spread_add.ent\",\"digest\":\"4509fc0730b07b1a6ac22fc1a34966a22eedbfcbfcffaef64146545588c714ee\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_ammo_spread_add_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_ammo_spread_add.ent",
      "digest": "4509fc0730b07b1a6ac22fc1a34966a22eedbfcbfcffaef64146545588c714ee"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_over_time_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage_over_time.ent\",\"digest\":\"06085c519a286327508be72b822a23e7b0b596dbddeae1b8872070dab46bccf3\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_over_time_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage_over_time.ent",
      "digest": "06085c519a286327508be72b822a23e7b0b596dbddeae1b8872070dab46bccf3"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_over_time_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage_over_time.ent\",\"digest\":\"06085c519a286327508be72b822a23e7b0b596dbddeae1b8872070dab46bccf3\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_over_time_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage_over_time.ent",
      "digest": "06085c519a286327508be72b822a23e7b0b596dbddeae1b8872070dab46bccf3"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_over_time_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage_over_time.ent\",\"digest\":\"06085c519a286327508be72b822a23e7b0b596dbddeae1b8872070dab46bccf3\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_over_time_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage_over_time.ent",
      "digest": "06085c519a286327508be72b822a23e7b0b596dbddeae1b8872070dab46bccf3"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_damage_over_time_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_damage_over_time.ent\",\"digest\":\"06085c519a286327508be72b822a23e7b0b596dbddeae1b8872070dab46bccf3\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_damage_over_time_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_damage_over_time.ent",
      "digest": "06085c519a286327508be72b822a23e7b0b596dbddeae1b8872070dab46bccf3"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_lifesteal_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_lifesteal.ent\",\"digest\":\"7b0e3401641c07cb43e484bdb5996f0688a25ce3fb9cf941348fdae79932eef5\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_lifesteal_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_lifesteal.ent",
      "digest": "7b0e3401641c07cb43e484bdb5996f0688a25ce3fb9cf941348fdae79932eef5"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_lifesteal_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_lifesteal.ent\",\"digest\":\"7b0e3401641c07cb43e484bdb5996f0688a25ce3fb9cf941348fdae79932eef5\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_lifesteal_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_lifesteal.ent",
      "digest": "7b0e3401641c07cb43e484bdb5996f0688a25ce3fb9cf941348fdae79932eef5"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_lifesteal_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_lifesteal.ent\",\"digest\":\"7b0e3401641c07cb43e484bdb5996f0688a25ce3fb9cf941348fdae79932eef5\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_lifesteal_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_lifesteal.ent",
      "digest": "7b0e3401641c07cb43e484bdb5996f0688a25ce3fb9cf941348fdae79932eef5"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_lifesteal_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_lifesteal.ent\",\"digest\":\"7b0e3401641c07cb43e484bdb5996f0688a25ce3fb9cf941348fdae79932eef5\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_lifesteal_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_lifesteal.ent",
      "digest": "7b0e3401641c07cb43e484bdb5996f0688a25ce3fb9cf941348fdae79932eef5"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_splash_damage_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_splash_damage.ent\",\"digest\":\"f99ba4f58bc292388ab9c3f251c9c3b5708859b787af7599f207f31d9fabfa4f\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_splash_damage_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_splash_damage.ent",
      "digest": "f99ba4f58bc292388ab9c3f251c9c3b5708859b787af7599f207f31d9fabfa4f"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_splash_damage_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_splash_damage.ent\",\"digest\":\"f99ba4f58bc292388ab9c3f251c9c3b5708859b787af7599f207f31d9fabfa4f\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_splash_damage_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_splash_damage.ent",
      "digest": "f99ba4f58bc292388ab9c3f251c9c3b5708859b787af7599f207f31d9fabfa4f"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_splash_damage_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_splash_damage.ent\",\"digest\":\"f99ba4f58bc292388ab9c3f251c9c3b5708859b787af7599f207f31d9fabfa4f\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_splash_damage_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_splash_damage.ent",
      "digest": "f99ba4f58bc292388ab9c3f251c9c3b5708859b787af7599f207f31d9fabfa4f"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_splash_damage_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_splash_damage.ent\",\"digest\":\"f99ba4f58bc292388ab9c3f251c9c3b5708859b787af7599f207f31d9fabfa4f\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_splash_damage_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_splash_damage.ent",
      "digest": "f99ba4f58bc292388ab9c3f251c9c3b5708859b787af7599f207f31d9fabfa4f"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_critical_chance_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_critical_chance.ent\",\"digest\":\"b295a45fd52cbd595904653f15c4167f862fcb23f5fc5f158918b9331fb6c164\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_critical_chance_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_critical_chance.ent",
      "digest": "b295a45fd52cbd595904653f15c4167f862fcb23f5fc5f158918b9331fb6c164"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_critical_chance_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_critical_chance.ent\",\"digest\":\"b295a45fd52cbd595904653f15c4167f862fcb23f5fc5f158918b9331fb6c164\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_critical_chance_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_critical_chance.ent",
      "digest": "b295a45fd52cbd595904653f15c4167f862fcb23f5fc5f158918b9331fb6c164"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_critical_chance_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_critical_chance.ent\",\"digest\":\"b295a45fd52cbd595904653f15c4167f862fcb23f5fc5f158918b9331fb6c164\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_critical_chance_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_critical_chance.ent",
      "digest": "b295a45fd52cbd595904653f15c4167f862fcb23f5fc5f158918b9331fb6c164"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_critical_chance_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_critical_chance.ent\",\"digest\":\"b295a45fd52cbd595904653f15c4167f862fcb23f5fc5f158918b9331fb6c164\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_critical_chance_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_critical_chance.ent",
      "digest": "b295a45fd52cbd595904653f15c4167f862fcb23f5fc5f158918b9331fb6c164"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_rate_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_rate.ent\",\"digest\":\"7f71c98f1f285ea9feb245c14d4a1a2e29305b9647cae47242186fe91db86320\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_rate_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_rate.ent",
      "digest": "7f71c98f1f285ea9feb245c14d4a1a2e29305b9647cae47242186fe91db86320"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_rate_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_rate.ent\",\"digest\":\"7f71c98f1f285ea9feb245c14d4a1a2e29305b9647cae47242186fe91db86320\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_rate_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_rate.ent",
      "digest": "7f71c98f1f285ea9feb245c14d4a1a2e29305b9647cae47242186fe91db86320"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_rate_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_rate.ent\",\"digest\":\"7f71c98f1f285ea9feb245c14d4a1a2e29305b9647cae47242186fe91db86320\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_rate_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_rate.ent",
      "digest": "7f71c98f1f285ea9feb245c14d4a1a2e29305b9647cae47242186fe91db86320"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_fire_rate_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_fire_rate.ent\",\"digest\":\"7f71c98f1f285ea9feb245c14d4a1a2e29305b9647cae47242186fe91db86320\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_fire_rate_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_fire_rate.ent",
      "digest": "7f71c98f1f285ea9feb245c14d4a1a2e29305b9647cae47242186fe91db86320"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_autoaim_advanced_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_autoaim.ent\",\"digest\":\"cc65439757868bd0b49840a97a5db2aa1ae8b884129528bd83e3f8b293e329c1\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_autoaim_advanced_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_autoaim.ent",
      "digest": "cc65439757868bd0b49840a97a5db2aa1ae8b884129528bd83e3f8b293e329c1"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_autoaim_extreme_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_autoaim.ent\",\"digest\":\"cc65439757868bd0b49840a97a5db2aa1ae8b884129528bd83e3f8b293e329c1\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_autoaim_extreme_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_autoaim.ent",
      "digest": "cc65439757868bd0b49840a97a5db2aa1ae8b884129528bd83e3f8b293e329c1"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_autoaim_standard_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_autoaim.ent\",\"digest\":\"cc65439757868bd0b49840a97a5db2aa1ae8b884129528bd83e3f8b293e329c1\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_autoaim_standard_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_autoaim.ent",
      "digest": "cc65439757868bd0b49840a97a5db2aa1ae8b884129528bd83e3f8b293e329c1"
    }
  },
  {
    "id": "f:[\"need\",\"rb:780310:22623738:00:bounded-projection\",\"loot-category\",\"selector:items/loot/weapon_mods/mod_autoaim_superior_item\",\"weapon_mod\",{\"pin\":\"growth\",\"member\":\"entities/items/loot/weapon_mods/mod_autoaim.ent\",\"digest\":\"cc65439757868bd0b49840a97a5db2aa1ae8b884129528bd83e3f8b293e329c1\"}]",
    "p": "need",
    "args": [
      "rb:780310:22623738:00:bounded-projection",
      "loot-category",
      "selector:items/loot/weapon_mods/mod_autoaim_superior_item",
      "weapon_mod"
    ],
    "source": {
      "pin": "growth",
      "member": "entities/items/loot/weapon_mods/mod_autoaim.ent",
      "digest": "cc65439757868bd0b49840a97a5db2aa1ae8b884129528bd83e3f8b293e329c1"
    }
  },
  {
    "id": "f:[\"contract\",\"construction\",\"payment\",{\"candidate\":\"R4 slot profile; conditional on effective request\"}]",
    "p": "contract",
    "args": [
      "construction",
      "payment"
    ],
    "source": {
      "candidate": "R4 slot profile; conditional on effective request"
    }
  },
  {
    "id": "f:[\"contract\",\"construction\",\"completion\",{\"candidate\":\"R4 slot profile; conditional on effective request\"}]",
    "p": "contract",
    "args": [
      "construction",
      "completion"
    ],
    "source": {
      "candidate": "R4 slot profile; conditional on effective request"
    }
  },
  {
    "id": "f:[\"contract\",\"construction\",\"placement\",{\"candidate\":\"R4 slot profile; conditional on effective request\"}]",
    "p": "contract",
    "args": [
      "construction",
      "placement"
    ],
    "source": {
      "candidate": "R4 slot profile; conditional on effective request"
    }
  },
  {
    "id": "f:[\"contract\",\"conversion\",\"activation\",{\"candidate\":\"R4 slot profile; conditional on effective request\"}]",
    "p": "contract",
    "args": [
      "conversion",
      "activation"
    ],
    "source": {
      "candidate": "R4 slot profile; conditional on effective request"
    }
  },
  {
    "id": "f:[\"contract\",\"conversion\",\"quantity_basis\",{\"candidate\":\"R4 slot profile; conditional on effective request\"}]",
    "p": "contract",
    "args": [
      "conversion",
      "quantity_basis"
    ],
    "source": {
      "candidate": "R4 slot profile; conditional on effective request"
    }
  },
  {
    "id": "f:[\"contract\",\"conversion\",\"output_credit\",{\"candidate\":\"R4 slot profile; conditional on effective request\"}]",
    "p": "contract",
    "args": [
      "conversion",
      "output_credit"
    ],
    "source": {
      "candidate": "R4 slot profile; conditional on effective request"
    }
  },
  {
    "id": "f:[\"contract\",\"conversion\",\"availability_over_horizon\",{\"candidate\":\"R4 slot profile; conditional on effective request\"}]",
    "p": "contract",
    "args": [
      "conversion",
      "availability_over_horizon"
    ],
    "source": {
      "candidate": "R4 slot profile; conditional on effective request"
    }
  }
];
const rules=[
  {
    "id": "R4-U01@1",
    "when": [
      [
        "port",
        "?c",
        "?a",
        "?p",
        "?d",
        "named",
        "?t"
      ]
    ],
    "emit": [
      "?c",
      "object-identity",
      "?t",
      "literal_identity"
    ],
    "reason": "named endpoint requires identity; scoped selector not Ref"
  },
  {
    "id": "R4-U02@1",
    "when": [
      [
        "port",
        "?c",
        "?a",
        "?p",
        "?d",
        "group",
        "?t"
      ]
    ],
    "emit": [
      "?c",
      "group-binding",
      "?p",
      "supported_binding"
    ],
    "reason": "group endpoint not a material object"
  },
  {
    "id": "R4-U03@1",
    "when": [
      [
        "bridge",
        "?c",
        "?t",
        "?ref"
      ]
    ],
    "emit": [
      "?c",
      "definition-applicability",
      "?t",
      "supported_scope"
    ],
    "reason": "potential old Ref does not grant new scope"
  },
  {
    "id": "R4-U04@1",
    "when": [
      [
        "offer",
        "?c",
        "?channel",
        "?a",
        "?t"
      ],
      [
        "need",
        "?c",
        "?channel",
        "?b",
        "?t"
      ]
    ],
    "different": [
      [
        "?a",
        "?b"
      ]
    ],
    "emit": [
      "?c",
      "relation-candidate",
      "?channel",
      "?a",
      "?b",
      "?t",
      "supported_relation"
    ],
    "reason": "matched typed endpoints, relationship remains candidate"
  },
  {
    "id": "R4-U05@1",
    "when": [
      [
        "behaviorSeed",
        "?c",
        "?a",
        "?k"
      ],
      [
        "intent",
        "?c",
        "?a",
        "effective"
      ],
      [
        "contract",
        "?k",
        "?s"
      ]
    ],
    "emit": [
      "?c",
      "mechanism-slot",
      "?a",
      "?k",
      "?s",
      "supported_effective"
    ],
    "reason": "effective goal activates relevant profile"
  }
];
function run(facts,rules,proofs=[]){
 const known=new Set(proofs.map(p=>JSON.stringify(p)));const out=new Map();
 const subst=(a,b)=>a.map(x=>typeof x==="string"&&x.startsWith("?")?b[x]:x);
 for(const r of rules){
 let states=[{b:{},sources:[]}];
 for(const [pred,...args] of r.when){
 const next=[];
 for(const s of states)for(const f of facts.filter(f=>f.p===pred&&f.args.length===args.length)){
 const b={...s.b};let ok=true;for(let i=0;i<args.length;i++){const t=args[i],v=f.args[i];if(typeof t==="string"&&t.startsWith("?")){if(Object.hasOwn(b,t)&&b[t]!==v){ok=false;break;}b[t]=v}else if(t!==v){ok=false;break;}}
 if(ok)next.push({b,sources:[...s.sources,f.id]});
 }states=next;
 }
 for(const s of states){if((r.different??[]).some(pair=>{const [a,b]=subst(pair,s.b);return a===b}))continue;const selector=subst(r.emit,s.b);if(selector.some(x=>x===undefined))throw Error("unbound variable "+r.id);const id=JSON.stringify(selector);let o=out.get(id);if(!o){o={demandId:"r4-demand:"+id,selector,requiredQualification:selector.at(-1),status:known.has(id)?"satisfied":"open",derivations:[]};out.set(id,o)}const deriv={rule:r.id,facts:s.sources};if(!o.derivations.some(x=>JSON.stringify(x)===JSON.stringify(deriv)))o.derivations.push(deriv)}
 }return [...out.values()].sort((a,b)=>a.demandId.localeCompare(b.demandId));
}
function check(facts,rules){
 const base=run(facts,rules), sel=(k)=>base.filter(x=>x.selector[1]===k),rel=sel("relation-candidate");
 const fact=(p,...args)=>({id:"synthetic:"+JSON.stringify([p,...args]),p,args,source:{synthetic:true}});
 const totalBy={};for(const x of base){let k=x.selector[1];totalBy[k]=(totalBy[k]??0)+1;}
 const relBy={};for(const x of rel){const k=x.selector[2];relBy[k]=(relBy[k]??0)+1;}
 const port=facts.find(f=>f.p==="port"&&f.args[4]==="group");
 const group=sel("group-binding").find(x=>x.selector[2]===port.args[2]);
 const noGroup=run(facts.filter(f=>f.id!==port.id),rules);
 const token=sel("object-identity").find(x=>x.selector[2]==="energy");
 const exact=run(facts,rules,[token.selector]);
 const wrong=run(facts,rules,[[...token.selector.slice(0,-1),"supported_effective"]]);
 const reduced=run(facts.filter(f=>f.p!=="intent"),rules);
 const cross=run([...facts,fact("offer","other-version","resource","wrong-version-provider","energy")],rules);
 const self=run([...facts,fact("offer","synthetic","resource","same","r"),fact("need","synthetic","resource","same","r")],rules);
 const novel=run([...facts,fact("offer","synthetic","novel-channel","novel-a","novel-token"),fact("need","synthetic","novel-channel","novel-b","novel-token")],rules);
 const duplicates=run([...facts,facts[0]],rules);
 const revRef={scope:"riftbreaker",id:"sample",revision:"r1"}, refKey=r=>JSON.stringify([r.scope,r.id,r.revision]);
 const registry=new Map([[refKey(revRef),{kind:"object",qualification:"candidate"}]]);
 const checks={uniqueDemandIDs:new Set(base.map(x=>x.demandId)).size===base.length,namedDedup:sel("object-identity").length===new Set(facts.filter(f=>f.p==="port"&&f.args[4]==="named").map(f=>f.args[5])).size,groupNotNamed:sel("group-binding").length===18,noCandidateTruth:base.every(x=>x.status==="open"),groupWithdrawal:!noGroup.some(x=>x.demandId===group.demandId),sharedConsumers:token.derivations.length===9,exactQualificationCloses:exact.find(x=>x.demandId===token.demandId).status==="satisfied",wrongQualificationCannotClose:wrong.find(x=>x.demandId===token.demandId).status==="open",goalSensitive:reduced.every(x=>x.selector[1]!=="mechanism-slot"),noCrossVersionJoin:cross.length===base.length,noSelfJoin:self.length===base.length,novelChannelNoRuleEdit:novel.some(x=>x.selector.includes("novel-channel")),duplicateNoChange:JSON.stringify(duplicates)===JSON.stringify(base),wrongRefRevisionRejected:!registry.has(refKey({...revRef,revision:"r2"})),candidateNotSupported:registry.get(refKey(revRef)).qualification!=="supported",noTruthFromRule:base.every(x=>x.derivations.length>0)};
 return {counts:{facts:facts.length,demands:base.length,byKind:totalBy,relations:relBy},checks,examples:{energy:token,group,resource:rel.find(x=>x.selector[2]==="resource"),damage:rel.find(x=>x.selector[2]==="damage-type"),loot:rel.find(x=>x.selector[2]==="loot-category"),slot:sel("mechanism-slot")[0]}};
}
const result=check(facts,rules);
console.log(JSON.stringify({pins,rules,...result},null,2));
if(!Object.values(result.checks).every(Boolean))process.exitCode=1;
