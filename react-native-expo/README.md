# Inttegro React Native + Expo demo

**Kora Market** is a tactile Expo storefront with category browsing, original
product imagery, finish selection, maker context, and a persistent checkout
bar. It asks a backend for a finalized checkout order, initializes
`@inttegro/react-native`, and presents the native Inttegro payment sheet.

The app uses the native Checkout transport and subscribes to privacy-safe SDK
telemetry for the lifetime of the React component. Expo Go cannot load custom
native modules, so run it as an Expo development build.

## Install and check

Use Node.js 24 and npm. The lockfile pins `@inttegro/react-native` 0.7.1
from npm. For iOS, install Xcode 26 or newer and CocoaPods. For Android,
install SDK Platform 37. Run these commands from `react-native-expo/`.

```sh
cp .env.example .env
npm ci
npm test
```

## Run

Set `EXPO_PUBLIC_INTTEGRO_DEMO_BACKEND_URL` in `.env` to the reachable
[companion backend](../MOBILE.md) origin. Use `http://127.0.0.1:3000` on
the iOS simulator or `http://10.0.2.2:3000` on the Android emulator.
Expo generates native projects from `app.config.js`. The configuration sets
Kotlin 2.3.21 so Expo 58 can read the Android SDK's Kotlin metadata.
If you generated native projects with a previous version, save any manual
native edits before regenerating them with `npx expo prebuild --clean --no-install`.
The Android run command downloads and verifies the native Maven archive.

```sh
npm run ios
# or
npm run android
```

The configured demo backend must expose `POST /mobile/orders` and return
`{ "orderId": "or_..." }`. That backend owns the merchant API
key and constructs the fixed GHS 50.00 Dawn Brew Set order. A completed client
result still requires authoritative server-side payment verification.

## Deploy the companion backend

[![Deploy to Cloudflare](../assets/providers/cloudflare-button.svg)](https://deploy.workers.cloudflare.com/?url=https://github.com/inttegro/inttegro-demos/tree/deploy-nextjs-v1.8.3)
[![Run backend with Docker](../assets/providers/docker-button.svg)](../nextjs/README.md#run-with-docker)
[![Deploy with Vercel](../assets/providers/vercel-button.svg)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Finttegro%2Finttegro-demos%2Ftree%2Fdeploy-nextjs-v1.8.3&project-name=inttegro-demo-nextjs&repository-name=inttegro-demo-nextjs&env=INTTEGRO_API_KEY%2CINTTEGRO_DEMO_PRODUCT_ID%2CINTTEGRO_DEMO_PRICE_ID%2CINTTEGRO_DEMO_CUSTOMER_ID%2CINTTEGRO_DEMO_PUBLIC_URL&envDescription=Add%20a%20dedicated%20Inttegro%20API%20key%2C%20active%20Product%20and%20Price%20IDs%2C%20demo%20Customer%20ID%2C%20and%20the%20public%20origin.&envLink=https%3A%2F%2Fstudio.inttegro.com%2Fkeys)

These buttons create the Next.js companion service in your own account. Put its
public origin in `EXPO_PUBLIC_INTTEGRO_DEMO_BACKEND_URL`. Keep the Inttegro
API key on the server. The buttons use release `v1.8.3`.

## Understand the integration

Start with [`src/demoBackend.ts`](./src/demoBackend.ts) for the merchant-backend
trust boundary, then read [`App.tsx`](./App.tsx) for sheet initialization,
presentation, telemetry, and result semantics. The `INTTEGRO:*` comments map
choices and alternatives to the shared [integration guide](../INTEGRATION_GUIDE.md)
and [machine-readable decision registry](../integration-decisions.json).
