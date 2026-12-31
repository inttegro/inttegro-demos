# Mobile demo boundary

Clone the demos repository and start the [Next.js backend](./nextjs/README.md).
Each app uses published SDKs and can be built without the Commerce checkout.

| Demo | Package | Source |
| --- | --- | --- |
| [SwiftUI](./ios-swiftui/README.md) | Inttegro 0.5.1 | [Swift Package Manager](https://github.com/inttegro/inttegro-sdk-ios/releases/tag/v0.5.1) |
| [Compose](./android-compose/README.md) | `com.inttegro:inttegro-payments:0.5.1` | [Maven release archive](https://github.com/inttegro/inttegro-sdk-android/releases/tag/v0.5.1) |
| [Flutter](./flutter/README.md) | `inttegro_flutter` 0.6.1 | [pub.dev](https://pub.dev/packages/inttegro_flutter/versions/0.6.1) |
| [React Native + Expo](./react-native-expo/README.md) | `@inttegro/react-native` 0.7.1 | [npm](https://www.npmjs.com/package/@inttegro/react-native/v/0.7.1) |

Flutter and Expo also use the native 0.5.1 releases. CocoaPods resolves the
iOS tag. On Android, the [installer](./scripts/install-android-sdk.sh) downloads
the published Maven archive, checks its SHA-256 digest and unpacks it under
`.inttegro/android/`. Keep the shared `scripts/` directory alongside the apps.

## Merchant backend contract

Mobile code never calls the merchant API with `INTTEGRO_API_KEY`. It asks its
own backend to create and finalize an immutable checkout order:

```http
POST /mobile/orders
Content-Type: application/json

{
  "attemptId": "mobile_01J..."
}
```

The successful response contains only the finalized order ID:

```json
{ "orderId": "or_..." }
```

The backend determines the authoritative account, customer, amount, currency,
line items, and supported payment methods. The Next.js demo implements this
route and creates a finalized GHS 50.00 order with
`payment_method_types: ["mobile_money"]`. It derives the idempotency key from
the client-generated attempt ID and returns no customer or credential data.

Configure the backend with `INTTEGRO_API_KEY`, `INTTEGRO_DEMO_PRODUCT_ID`,
`INTTEGRO_DEMO_PRICE_ID` and `INTTEGRO_DEMO_CUSTOMER_ID`. The SDK uses the
order ID to look up the order and submit payment. The merchant server must
verify payment before fulfillment.

## Native execution

All four apps use the SDK's native Checkout transport. SwiftUI and Compose
consume it directly. The React Native and Flutter apps call the same native
implementations through their registered bridges. Expo must run as a
development build, and Flutter platform shells are generated locally as
documented in that demo.

The demo backend requests Mobile Money only. The SDK can also present cards,
wallets and other eligible methods when the merchant and order allow them.

For a checkout test, use a test merchant and matching catalogue and customer
records. Open the product, start checkout, confirm the GHS 50.00 total,
then complete the Mobile Money prompts. Verify the same order on the server
before treating the payment as complete. Screenshot mode uses a fixture and
cannot verify a payment.

## Host telemetry

Each app connects the privacy-safe payment-sheet event stream to a host-owned
sink and cleans it up with the host lifecycle:

| App | Host sink | Lifecycle boundary |
| --- | --- | --- |
| SwiftUI | Unified logging | Event handler owned by the presented sheet |
| Compose | Logcat | Remembered telemetry source for the screen |
| React Native | `console.info` | Effect subscription cleanup |
| Flutter | `debugPrint` | Stream subscription canceled in `dispose` |

The demos log the random flow ID, event name, sequence, operation, HTTP status,
bounded gateway request ID, and safe error type. They do not log checkout
payloads, customer fields, payment credentials, or mobile-money account
numbers.

## Device verification

Before a mobile SDK release, run the same journey on an iPhone simulator or
device and an Android emulator or device, directly and through both
cross-platform bridges:

1. Enable VoiceOver or TalkBack and confirm the product actions, payment-method
   choices, fields, close control, and pay action have useful labels and focus
   order.
2. Increase the platform text size and confirm the medium and large sheet
   detents remain usable without clipped controls.
3. Open, drag, dismiss, and reopen the sheet; rotate Android while it is open;
   and background then foreground the app during an authorization wait.
4. Confirm a second tap cannot create a concurrent order, a canceled sheet is
   reported once, and terminal telemetry is emitted once.
5. Repeat with the backend offline and with an unsupported attached method;
   confirm the app shows a safe failure and logs no private payload.
