export default ({ config }) => {
  const repository = new URL('../.inttegro/android/0.5.1/inttegro-maven/', import.meta.url);
  return {
    ...config,
    plugins: [
      [
        'expo-build-properties',
        {
          android: {
            minSdkVersion: 26,
            compileSdkVersion: 37,
            // Expo 58 defaults to Kotlin 2.2, which cannot read the native SDK's 2.4 metadata.
            kotlinVersion: '2.3.21',
            extraMavenRepos: [repository.href],
          },
          ios: {
            extraPods: [
              {
                name: 'Inttegro',
                git: 'https://github.com/inttegro/inttegro-sdk-ios.git',
                tag: 'v0.5.1',
              },
            ],
          },
        },
      ],
    ],
  };
};
