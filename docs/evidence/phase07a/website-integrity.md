# Website integrity

| File | SHA-256 before | SHA-256 after | Result |
| --- | --- | --- | --- |
| `apps/web/README.md` | `95c04bdbe52bfde76414a3b9c8368656c09ca2723953dd4b03baf37656158d5b` | `95c04bdbe52bfde76414a3b9c8368656c09ca2723953dd4b03baf37656158d5b` | Identical |
| `apps/web/assets/css/app.css` | `8b82492bc8efd301d1f42b9a2e3412446a2d0ad48a48de81182a37e2bb918c2f` | `8b82492bc8efd301d1f42b9a2e3412446a2d0ad48a48de81182a37e2bb918c2f` | Identical |
| `apps/web/assets/css/reference.css` | `67266b61a0129c41f37270106fad93b82586308a0606ba178cd3f31f8cc99675` | `7ffd6055469aa4ec39e7d55ac8e2b7096b6b1fa8313e015c796205ce627b0d15` | Three-column grid after sensor removal. |
| `apps/web/assets/icons/leaf.svg` | `fee8a45d04270ad7a74824caf09b6c43f31bf0b1f1f86c875ad9238cdc4eb1de` | `fee8a45d04270ad7a74824caf09b6c43f31bf0b1f1f86c875ad9238cdc4eb1de` | Identical |
| `apps/web/assets/icons/plantiq.svg` | `d8f93bae92b7c841e84cd59091cfe800f6e24470f2e496ee2932e57b277f957a` | `d8f93bae92b7c841e84cd59091cfe800f6e24470f2e496ee2932e57b277f957a` | Identical |
| `apps/web/assets/js/api.js` | `2652bd0fddbce4f20d3c7f918eaa6bd506140fbd3914372a48991d29f4f43ff0` | `bed383e61be9535123984976e8d3c7ef67b9e31fbd28c4ed3ab05cc8661dc1e7` | Accept three measurements and three threshold contracts. |
| `apps/web/assets/js/app.js` | `c05fea989ddd584c8497db2f090495e547d6540aff0cbf4526fe59f08c977283` | `c05fea989ddd584c8497db2f090495e547d6540aff0cbf4526fe59f08c977283` | Identical |
| `apps/web/assets/js/chart.js` | `07f68d29cd3bc26c7ad24a63176d41bed961336679153c0f33aaccab94c20ebb` | `2722ea03286563e53a831fd53ec0ae8d97a81706138b42a9e788c51b3bf27cdd` | Remove illuminance axis branch. |
| `apps/web/assets/js/data.js` | `4579e6d4ca6be616581715bbfa080c92cf931fdd132c28b0186cf8057568cb76` | `66691f96e59d7528976e0253bd7dd81eab87bc38db139f24a439c7cf96069d5a` | Three active measurement definitions and CSV fields. |
| `apps/web/assets/js/decisions.js` | `d792cf0192fced28380f22fa3c0612683735cf934ef99f25c4964d071f8a6790` | `d792cf0192fced28380f22fa3c0612683735cf934ef99f25c4964d071f8a6790` | Identical |
| `apps/web/assets/js/poll.js` | `9f1d361e0f469568bd9853a07369a0f6fc081207fe03ab5b7c76fc736f7e4724` | `9f1d361e0f469568bd9853a07369a0f6fc081207fe03ab5b7c76fc736f7e4724` | Identical |
| `apps/web/assets/js/settings.js` | `f5f24b6d4a280c580d86c8203864f596a22ef2ad3e66821289470548d8911558` | `97e14aa669dff313178063cd152aaf0ac77c561906209c7dc62903690260934d` | Remove the illuminance form group. |
| `apps/web/assets/js/telegram.js` | `62af7fdf3524cef13a5db82ae2d5dd5855aca4bad9bcdf6bfd919172b294dcfd` | `62af7fdf3524cef13a5db82ae2d5dd5855aca4bad9bcdf6bfd919172b294dcfd` | Identical |
| `apps/web/assets/js/view.js` | `14011df926076105fbb75fcaa6379f94dfae80518d3f1f3a372139c1a3ccdb9d` | `5205e75975bff3c71e1b1436b0fcfc0fb7577682e8d417d01d6419000551d161` | Map only active metrics to thresholds. |
| `apps/web/assets/vendor/chart.LICENSE.md` | `41a84aa2caba645f966a18d9c2056b73e6d3a81d80bc0046bc0011a2634d4cce` | `41a84aa2caba645f966a18d9c2056b73e6d3a81d80bc0046bc0011a2634d4cce` | Identical |
| `apps/web/assets/vendor/chart.umd.min.js` | `84d0e233daba702b8f77d669d8c137cad36d441a10f200b6f2d3ab553bdfcf6b` | `84d0e233daba702b8f77d669d8c137cad36d441a10f200b6f2d3ab553bdfcf6b` | Identical |
| `apps/web/assets/vendor/color.LICENSE.md` | `2859c50313bad2ba77b081410c477beaf92b60ca13a77a248d89859a6dd6ac81` | `2859c50313bad2ba77b081410c477beaf92b60ca13a77a248d89859a6dd6ac81` | Identical |
| `apps/web/index.html` | `83ead3766009d76e27e01de1448c0550af168d6853cd4576bb15f1bafa7a61a1` | `83ead3766009d76e27e01de1448c0550af168d6853cd4576bb15f1bafa7a61a1` | Identical |
| `apps/web/package.json` | `8a62608323a6c461de521f63c10237aed44ab9d357f0fa912fafa4e36ebf3809` | `8a62608323a6c461de521f63c10237aed44ab9d357f0fa912fafa4e36ebf3809` | Identical |
| `apps/web/tests/browser.py` | `3f072a06bcdca25f06b4b49d9a128c36ca6e991a9722c11039adf43ba25271d8` | `c13ac5bf4f6ef395b522041cdf42140abbbb6c483999c031cedae1d9a5d9e9db` | Three cards, zero humidity fixture and synchronized pending request. |
| `apps/web/tests/browser_phase04.py` | `d07aa94c5969ecdcf6f2c85c3e54a8ef119771fda82b8a152638f64a9c587898` | `39a3c67af8a43f06c91c8f31f384d379a3c402e9257cc1c5d41ae17f542e2ed4` | Verify environmental options for temperature and humidity. |
| `apps/web/tests/browser_phase05.py` | `ca5845106f4e6fcb489f665a67fb5e7f21bed1c694c32ae196f81d61a41cfffe` | `263bf4eee7861418dc20ff5435971a9b551991c7a1d3facdffec48ecc079aa8f` | Remove retired simulator cases. |
| `apps/web/tests/browser_phase06.py` | `6334a9a19a9921436ef681af4740ee30a5e24c1408146771c9d7cbd9687b45ff` | `6334a9a19a9921436ef681af4740ee30a5e24c1408146771c9d7cbd9687b45ff` | Identical |
| `apps/web/tests/logic.test.js` | `ab6318e2d8cb1525a0a230806459db91b341d6036af4c260b9817bf15b293aea` | `9d94f9560902539c4f6d58b20e3bc474964850a1cc5cc07f531d5cfd9b218db1` | Checks three-column measurement export and zero value. |
| `apps/web/tests/requirements.txt` | `237f68beb9e5198d94b217868a1d08f3a26a58f9d9837a10b3ce09bec8a8727f` | `237f68beb9e5198d94b217868a1d08f3a26a58f9d9837a10b3ce09bec8a8727f` | Identical |
