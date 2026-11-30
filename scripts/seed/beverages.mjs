export const beverages = [
  {
    slug: "espresso",
    order: 1,
    title: "Espresso",
    category: "Espresso-based",
    excerpt: "The foundation of every café menu: a short, intense, syrupy shot topped with golden crema.",
    video: "sopvw9LC4s8",
    tags: ["espresso", "classic", "italian"],
    date: "2026-11-24",
    beverage: {
      ingredients: ["18 g freshly ground espresso coffee", "Filtered water at 92–94 °C"],
      ratio: "1:2 (18 g in, 36 g out)",
      cup: "60–90 ml demitasse, pre-warmed",
      time: "25–30 seconds",
      facts: [
        "The word 'espresso' is usually explained as 'pressed out' in Italian.",
        "Luigi Bezzera and Desiderio Pavoni brought commercial espresso machines to Milan in the early 1900s.",
        "Achille Gaggia's 1948 lever machine created the crema we know today.",
      ],
    },
    body: `Espresso is coffee brewed under about 9 bar of pressure. It is the base of almost every drink on this list, so mastering it comes first.

## How to make it

1. Flush the group head and dry the basket.
2. Dose 18 g of coffee, distribute evenly and tamp level.
3. Lock in and start brewing immediately.
4. Stop at 36 g in the cup, aiming for 25–30 seconds.
5. Stir the crema in, then taste.

## What it should taste like

Sweet, balanced acidity, a heavy body and a long finish. If it is sour, grind finer; if it is bitter, grind coarser.

## Serve it like an Italian

With a small glass of sparkling water to cleanse the palate **before** you drink, not after.`,
  },
  {
    slug: "americano",
    order: 2,
    title: "Americano",
    category: "Espresso-based",
    excerpt: "Espresso lengthened with hot water: the body of filter coffee with the flavour of espresso.",
    video: "PFReKCM8Bck",
    tags: ["americano", "black coffee"],
    date: "2026-10-26",
    beverage: {
      ingredients: ["Double espresso (36 g)", "150–200 ml hot water at about 85–90 °C"],
      ratio: "About 1 part espresso to 4–5 parts water",
      cup: "240–350 ml cup",
      time: "Under a minute",
      facts: [
        "A popular story says American soldiers in Italy during World War II diluted espresso to taste like coffee from home.",
        "Pouring espresso onto water keeps more crema; this version is sometimes called a long black.",
        "An Aerocano uses an aerated, foamed Americano for a creamy texture without milk.",
      ],
    },
    body: `A simple drink that shows off a good espresso. The water opens the coffee up and makes it easier to drink slowly.

## How to make it

1. Fill the cup with 150–200 ml of hot water. Slightly below boiling keeps it from tasting harsh.
2. Pull a double espresso **directly on top** of the water.
3. Serve as it is. Add milk on the side if the guest asks.

## Iced Americano

Fill a glass with ice, add 150 ml cold water, then pour the espresso on top.

## Long black vs Americano

A **long black** (Australia and New Zealand) is espresso on top of water, with crema intact and a stronger taste. An **Americano** is traditionally water added to espresso. Today the names are often used interchangeably.`,
  },
  {
    slug: "cappuccino",
    order: 3,
    title: "Cappuccino",
    category: "Milk-based",
    excerpt: "Espresso, steamed milk and a thick, velvety cap of foam in perfect balance.",
    video: "2J0qG7gVfZI",
    cover: "ztLmhuSo5yY",
    featured: true,
    tags: ["cappuccino", "milk", "foam", "italian"],
    date: "2026-11-24",
    beverage: {
      ingredients: ["Double espresso (36 g)", "About 120 ml cold whole milk", "Optional: cocoa or cinnamon dusting"],
      ratio: "Roughly one-third espresso, one-third milk, one-third foam",
      cup: "150–180 ml cup",
      time: "2 minutes",
      facts: [
        "The name comes from the Capuchin friars, whose brown robes match the drink's colour.",
        "In Italy, cappuccino is a breakfast drink; ordering one after lunch marks you as a tourist.",
        "A 'dry' cappuccino has more foam and less milk; a 'wet' one has more milk.",
      ],
    },
    body: `The cappuccino is about **texture**. The foam should be thick but still silky, never stiff or dry.

## How to make it

1. Pull a double espresso into a warmed 150–180 ml cup.
2. Stretch the milk for longer than for a latte, a 30–40% volume increase, until the pitcher is warm.
3. Texture to 60 °C, spinning the milk to polish the foam.
4. Tap and swirl, then pour quickly into the centre so the foam rises above the rim in a dome.
5. Finish with a simple heart, or a light dusting of cocoa.

## Taste

Rich and creamy, with the espresso still clearly present. If it tastes milky and weak, use a smaller cup.`,
  },
  {
    slug: "latte",
    order: 4,
    title: "Caffè Latte",
    category: "Milk-based",
    excerpt: "Smooth, milky and comforting: the world's favourite canvas for latte art.",
    video: "34CKy8K8j8c",
    tags: ["latte", "milk", "latte art"],
    date: "2026-10-27",
    beverage: {
      ingredients: ["Double espresso (36 g)", "200–280 ml cold milk", "Optional: syrup of your choice"],
      ratio: "About 1 part espresso to 5–6 parts milk",
      cup: "240–350 ml cup or glass",
      time: "2 minutes",
      facts: [
        "'Caffè latte' simply means 'milk coffee' in Italian. Order a 'latte' in Italy and you will get a glass of milk.",
        "Latte art grew popular in Seattle in the 1980s and 1990s, popularised by baristas such as David Schomer.",
        "Iced lattes are among the most-ordered coffee drinks in the world.",
      ],
    },
    body: `The latte is gentle and milky, with a thin layer of microfoam that is ideal for latte art.

## How to make it

1. Pull a double espresso into a warmed cup. Add syrup first if using.
2. Stretch the milk briefly, a 10–20% increase, then texture until 60 °C.
3. Swirl the pitcher until glossy.
4. Pour high to mix, then low to draw a rosetta, tulip or swan.

## Iced latte

Ice, then cold milk, then espresso poured slowly on top for that layered look. No steaming needed.

## Make it your own

Vanilla, caramel and hazelnut are the classics. In the Gulf, a spoon of date syrup or a pinch of cardamom is a beautiful local twist.`,
  },
  {
    slug: "flat-white",
    order: 5,
    title: "Flat White",
    category: "Milk-based",
    excerpt: "Stronger than a latte and silkier than a cappuccino, with a thin, glossy layer of microfoam.",
    video: "8bEl4px5DtE",
    tags: ["flat white", "microfoam", "ristretto"],
    date: "2026-10-10",
    beverage: {
      ingredients: ["Double ristretto (18 g in, about 27 g out)", "About 120 ml cold whole milk"],
      ratio: "About 1 part espresso to 4 parts milk",
      cup: "150–180 ml cup",
      time: "2 minutes",
      facts: [
        "Australia and New Zealand both claim the flat white as their invention, from the 1980s.",
        "It is called 'flat' because the foam layer is thin and flat, only about half a centimetre.",
        "Ristretto shots give the drink its strong, sweet coffee flavour.",
      ],
    },
    body: `The flat white is the barista's drink: coffee-forward, velvety and simple.

## How to make it

1. Pull a double ristretto, a shorter ratio around 1:1.5, into a small cup.
2. Stretch the milk only slightly, around 10%. You want silk, not foam.
3. Texture to 55–60 °C, a little cooler than a latte for extra sweetness.
4. Pour close to the surface for a small, crisp tulip or heart.

## The difference in one line

Latte: more milk, more foam. Flat white: less milk, thinner foam, stronger coffee.`,
  },
  {
    slug: "cortado",
    order: 6,
    title: "Cortado",
    category: "Milk-based",
    excerpt: "Equal parts espresso and warm milk, a small Spanish drink with big flavour.",
    video: "e_OPwvkolgU",
    tags: ["cortado", "spain", "small drinks"],
    date: "2026-10-30",
    beverage: {
      ingredients: ["Double espresso (36 g)", "About 40–60 ml steamed milk with very little foam"],
      ratio: "1:1 espresso to milk",
      cup: "120–150 ml glass (often a Gibraltar glass)",
      time: "90 seconds",
      facts: [
        "'Cortado' comes from the Spanish 'cortar', to cut. The milk cuts the espresso's intensity.",
        "In San Francisco, cortados are often called 'Gibraltars' after the glass they are served in.",
        "The Portuguese 'pingado' and the Cuban 'cortadito' are close cousins; the cortadito is sweetened.",
      ],
    },
    body: `A cortado softens espresso without hiding it. It is the perfect afternoon drink.

## How to make it

1. Pull a double espresso into a small glass.
2. Steam a small amount of milk with minimal stretching, just warm and smooth.
3. Pour gently until the glass is full, in about equal parts with the espresso.

## Tip

Steam at least 100 ml even though you only need half. Very small amounts of milk are hard to texture well.`,
  },
  {
    slug: "macchiato",
    order: 7,
    title: "Espresso Macchiato",
    category: "Espresso-based",
    excerpt: "Espresso 'stained' with a spoonful of milk foam. Small, strong and elegant.",
    video: "3aIaARWBARA",
    tags: ["macchiato", "espresso", "italian"],
    date: "2026-10-30",
    beverage: {
      ingredients: ["Single or double espresso", "1–2 teaspoons of milk foam"],
      ratio: "Mostly espresso, with a dot of foam",
      cup: "60–90 ml demitasse",
      time: "1 minute",
      facts: [
        "'Macchiato' means 'stained' or 'marked' in Italian.",
        "Baristas originally marked espresso with foam so servers could tell it apart from plain espresso.",
        "A 'latte macchiato' is the opposite: milk stained with espresso, served in a tall glass.",
      ],
    },
    body: `The classic macchiato is often confused with the large, sweet, layered drinks with the same name on chain menus. Here is the original.

## How to make it

1. Pull an espresso into a warmed demitasse.
2. Steam a small amount of milk with plenty of foam.
3. Spoon a dot of foam onto the centre of the crema, or pour a tiny heart.

## Latte macchiato

Fill a tall glass with steamed milk and foam, then pour espresso slowly through the foam. It forms three beautiful layers: milk, coffee and foam.`,
  },
  {
    slug: "mocha",
    order: 8,
    title: "Caffè Mocha",
    category: "Specialty",
    excerpt: "Espresso, chocolate and steamed milk: dessert in a cup, and a nod to Yemen's historic coffee port.",
    video: "AAM6mSA9g9A",
    tags: ["mocha", "chocolate", "dessert"],
    date: "2026-10-14",
    beverage: {
      ingredients: [
        "Double espresso (36 g)",
        "20–30 g chocolate sauce or melted dark chocolate",
        "200 ml steamed milk",
        "Optional: whipped cream and cocoa",
      ],
      ratio: "1 part espresso, 1 part chocolate, 5 parts milk",
      cup: "240–350 ml cup",
      time: "3 minutes",
      facts: [
        "The name comes from Mocha in Yemen, the port that dominated the coffee trade in the 1600s and 1700s.",
        "Some Yemeni coffees naturally taste chocolatey, which may have helped link the name to chocolate.",
        "A white mocha uses white chocolate. The iced shaken version is a café favourite.",
      ],
    },
    body: `The mocha is a crowd-pleaser, especially for people new to coffee.

## How to make it

1. Add the chocolate sauce to the cup.
2. Pull the espresso directly onto the chocolate and stir until smooth.
3. Steam the milk as for a latte.
4. Pour and finish with latte art, or whipped cream and a dusting of cocoa.

## Iced shaken white mocha

Shake a double espresso with white chocolate sauce and ice until frothy. Pour into a glass, top with cold milk and add cold foam if you like.

## Better chocolate, better mocha

Use a good dark chocolate (60–70% cocoa) melted with a splash of milk. It is less sweet and lets the coffee show through.`,
  },
  {
    slug: "affogato",
    order: 9,
    title: "Affogato",
    category: "Specialty",
    excerpt: "A scoop of vanilla gelato 'drowned' in hot espresso. Italy's simplest, most perfect dessert.",
    cover: "G4-zQ7vPpoU",
    tags: ["affogato", "dessert", "gelato", "italian"],
    date: "2026-10-27",
    beverage: {
      ingredients: [
        "1 scoop (about 60 g) vanilla gelato or ice cream",
        "Single or double espresso",
        "Optional: amaretti crumbs, chocolate shavings",
      ],
      ratio: "1 scoop to 1 shot",
      cup: "Small glass or bowl, chilled",
      time: "1 minute",
      facts: [
        "'Affogato' means 'drowned' in Italian.",
        "It is served as a dessert, not a drink, and usually eaten with a spoon.",
        "Try it with pistachio gelato or with a cold-brew concentrate in summer.",
      ],
    },
    body: `Two ingredients, thirty seconds, and one of the best things you can do with espresso.

## How to make it

1. Chill the glass in the freezer for 10 minutes.
2. Scoop a firm ball of gelato into the glass.
3. Pull the espresso into a small jug.
4. Pour the hot espresso over the gelato at the table and serve immediately.

## Which coffee?

A sweet, chocolatey espresso is the classic pairing. A fruity Ethiopian shot over vanilla gelato tastes like berries and cream.`,
  },
  {
    slug: "cold-brew",
    order: 10,
    title: "Cold Brew",
    category: "Cold Coffee",
    excerpt: "Coffee steeped in cold water for 12–18 hours: smooth, sweet, low in acidity and perfect for hot days.",
    video: "-9DQlTEdIUM",
    cover: "ROs8HiGEu7s",
    trending: true,
    tags: ["cold brew", "iced coffee", "summer"],
    date: "2026-11-29",
    beverage: {
      ingredients: ["100 g coarsely ground coffee", "800 ml cold filtered water", "Ice, plus water or milk to dilute"],
      ratio: "1:8 concentrate, diluted about 1:1 to serve",
      cup: "Tall glass with ice",
      time: "12–18 hours in the fridge",
      facts: [
        "Cold brew is not the same as iced coffee. Iced coffee is brewed hot and then chilled.",
        "Cold water extracts fewer acids and bitter compounds, so cold brew tastes smoother.",
        "Kyoto-style cold drip brews one drop at a time over many hours.",
      ],
    },
    body: `Cold brew is easy to make at home and keeps in the fridge for up to two weeks as a concentrate.

## How to make it

1. Grind 100 g of coffee coarsely, like breadcrumbs.
2. Stir it into 800 ml of cold filtered water until all grounds are wet.
3. Cover and refrigerate for 12–18 hours.
4. Strain through a fine sieve, then a paper filter.
5. Serve over ice, diluted 1:1 with water or milk.

## Cold brew vs iced coffee

**Iced coffee** is brewed hot, often directly over ice, so it keeps bright acidity and aroma. **Cold brew** is steeped cold, so it is rounder, sweeter and lower in acidity. Neither is better; they are different drinks.

## Café favourite: vanilla cold foam

Blend cold milk, a little cream and vanilla syrup with a handheld frother until thick. Spoon it over cold brew; it floats like a cloud.`,
  },
];
