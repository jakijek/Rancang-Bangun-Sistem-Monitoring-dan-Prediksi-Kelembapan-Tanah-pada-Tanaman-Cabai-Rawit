const {withProjectBuildGradle} = require('expo/config-plugins');
const googleServicesFile = process.env.PLANTIQ_GOOGLE_SERVICES_FILE;
const localNdk = process.env.PLANTIQ_ANDROID_NDK_VERSION;

function withLocalNdk(config) {
  if (localNdk && !/^\d+\.\d+\.\d+$/.test(localNdk)) throw new Error('PLANTIQ_ANDROID_NDK_VERSION must be an installed NDK version.');
  return withProjectBuildGradle(config, project => {
    const marker = 'apply plugin: "expo-root-project"';
    const source = project.modResults.contents.replace(/^ext\.ndkVersion = "[\d.]+"\r?\n/m, '');
    if (localNdk && !source.includes(marker)) throw new Error('Expo Android root plugin declaration is missing.');
    project.modResults.contents = localNdk ? source.replace(marker, 'ext.ndkVersion = "' + localNdk + '"\n' + marker) : source;
    return project;
  });
}

module.exports = {
  expo: {
    name: 'PlantIQ',
    slug: 'plantiq',
    version: '0.7.0',
    orientation: 'portrait',
    userInterfaceStyle: 'light',
    icon: './assets/icon.png',
    android: {
      package: 'com.plantiq.app',
      versionCode: 7,
      allowBackup: false,
      adaptiveIcon: {foregroundImage: './assets/adaptive.png', backgroundColor: '#504638'},
      ...(googleServicesFile ? {googleServicesFile} : {}),
      blockedPermissions: ['android.permission.READ_EXTERNAL_STORAGE', 'android.permission.WRITE_EXTERNAL_STORAGE',
        'android.permission.SYSTEM_ALERT_WINDOW', 'android.permission.RECORD_AUDIO'],
    },
    plugins: [
      withLocalNdk,
      'expo-secure-store',
      ['expo-notifications', {icon: './assets/notification.png', color: '#504638', defaultChannel: 'plantiq'}],
      ['expo-build-properties', {android: {usesCleartextTraffic: false}}],
      ['expo-splash-screen', {image: './assets/adaptive.png', imageWidth: 150, backgroundColor: '#F5F3EF'}],
    ],
  },
};
