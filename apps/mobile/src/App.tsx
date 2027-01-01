import React, {useEffect, useState} from 'react';
import {Pressable, StyleSheet, Text, View} from 'react-native';
import Ionicons from '@expo/vector-icons/Ionicons';
import {NavigationContainer, DefaultTheme, createNavigationContainerRef, type NavigatorScreenParams} from '@react-navigation/native';
import {createNativeStackNavigator, type NativeStackScreenProps} from '@react-navigation/native-stack';
import {createBottomTabNavigator} from '@react-navigation/bottom-tabs';
import {SafeAreaProvider, SafeAreaView, useSafeAreaInsets} from 'react-native-safe-area-context';
import {QueryClientProvider} from '@tanstack/react-query';
import {StatusBar} from 'expo-status-bar';
import Svg, {Path} from 'react-native-svg';
import type {Notice} from './api';
import {Forecast, History, Home, WateringScreen} from './monitoring';
import {Inbox, type InboxPage, notificationRoute, PushMaintenance, type Reference, useNotificationTaps} from './notifications';
import {Bot, Devices, Settings} from './settings';
import {queryClient, ScopeProvider, SessionProvider, useAuth, useScope} from './state';
import {Action, colors, Field, type IconName, Page, styles, useAccountQuery, Waiting} from './ui';

type Tabs = {Beranda: undefined; Data: undefined; Prediksi: undefined; Bot: undefined; Setelan: undefined};
type Root = {Tabs: NavigatorScreenParams<Tabs> | undefined; Notifications: {reference?: Reference} | undefined;
  Watering: undefined; Device: undefined};
const Stack = createNativeStackNavigator<Root>();
const Tab = createBottomTabNavigator<Tabs>();
const navigation = createNavigationContainerRef<Root>();
const icons: Record<keyof Tabs, IconName> = {Beranda: 'home-outline', Data: 'bar-chart-outline',
  Prediksi: 'trending-up-outline', Bot: 'paper-plane-outline', Setelan: 'settings-outline'};
const theme = {...DefaultTheme, colors: {...DefaultTheme.colors, primary: colors.brown, background: colors.background,
  card: colors.paper, text: colors.ink, border: colors.separator, notification: colors.warning}};

function Logo() {
  return <View style={styles.row}>
    <View style={local.logo}>
      <Svg width={19} height={19} viewBox="0 0 24 24" fill="none" stroke={colors.champagne} strokeWidth={1.7}
        strokeLinecap="round" strokeLinejoin="round" accessible={false}>
        <Path d="M20 4c-7 0-13 4-13 11a5 5 0 0 0 5 5c7 0 9-8 8-16Z"/>
        <Path d="M4 21c2-6 7-10 12-13"/>
      </Svg>
    </View>
    <Text style={local.brand}>PlantIQ</Text>
  </View>;
}
function Login() {
  const {login, busy, error, restoring, retryRestore} = useAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  return <SafeAreaView style={styles.page}>
    <Page><View style={local.login}>
        <Logo/>
        {restoring ? <Waiting/> : <>
          <Text accessibilityRole="header" style={styles.title}>Masuk</Text>
          <View style={styles.card}>
            <Field label="Nama pengguna" editable={!busy} value={username} onChangeText={setUsername}
              autoComplete="username" autoCapitalize="none" autoCorrect={false} maxLength={80}/>
            <Field label="Kata sandi" editable={!busy} value={password} onChangeText={setPassword}
              autoComplete="current-password" autoCapitalize="none" secureTextEntry={!showPassword} maxLength={256}
              onSubmitEditing={() => void login(username, password)}/>
            <Action secondary label={showPassword ? 'Sembunyikan kata sandi' : 'Tampilkan kata sandi'}
              icon={showPassword ? 'eye-off-outline' : 'eye-outline'} onPress={() => setShowPassword(value => !value)}/>
            {!!error && <Text accessibilityRole="alert" style={styles.error}>{error}</Text>}
            {retryRestore && <Action secondary label="Coba pulihkan sesi" onPress={retryRestore}/>}
            <Action label={busy ? 'Memeriksa sesi…' : 'Masuk'} disabled={busy} onPress={() => void login(username, password)}/>
          </View>
        </>}
    </View></Page>
  </SafeAreaView>;
}

function Bell({open}: {open: () => void}) {
  const {source} = useScope();
  const events = useAccountQuery<InboxPage>('/mobile/notifications?limit=1');
  const unread = events.data?.unread ?? 0;
  return <View style={styles.row}>
    {source && <Text style={styles.badge}>{source}</Text>}
    <Pressable accessibilityRole="button" accessibilityLabel={`Notifikasi${unread ? ', ' + unread + ' belum dibaca' : ''}`}
      onPress={open} style={local.bell}>
      <Ionicons name="notifications-outline" size={23} color={colors.brown}/>
      {!!unread && <Text style={local.unread}>{unread > 99 ? '99+' : unread}</Text>}
    </Pressable>
  </View>;
}

function HomeTab() {
  return <Home prediction={() => navigation.navigate('Tabs', {screen: 'Prediksi'})}
    watering={() => navigation.navigate('Watering')} settings={() => navigation.navigate('Tabs', {screen: 'Setelan'})}
    history={() => navigation.navigate('Tabs', {screen: 'Data'})}/>;
}
function SettingsTab() {
  return <Settings devices={() => navigation.navigate('Device')} bot={() => navigation.navigate('Tabs', {screen: 'Bot'})}
    inbox={() => navigation.navigate('Notifications')}/>;
}
function MainTabs() {
  const insets = useSafeAreaInsets();
  return <Tab.Navigator safeAreaInsets={{bottom: Math.max(insets.bottom, 20)}} screenOptions={({route}) => ({
    headerShown: false, tabBarIcon: ({color, size}) => <Ionicons name={icons[route.name]} color={color} size={size}/>,
    tabBarHideOnKeyboard: true,
    tabBarActiveTintColor: colors.brown, tabBarInactiveTintColor: colors.muted,
    tabBarStyle: {backgroundColor: colors.paper, borderTopColor: colors.separator, minHeight: 54},
    tabBarLabelStyle: {fontSize: 11, fontWeight: '600'},
  })}>
    <Tab.Screen name="Beranda" component={HomeTab}/>
    <Tab.Screen name="Data" component={History}/>
    <Tab.Screen name="Prediksi" component={Forecast}/>
    <Tab.Screen name="Bot" component={Bot}/>
    <Tab.Screen name="Setelan" component={SettingsTab}/>
  </Tab.Navigator>;
}
function InboxScreen({route}: NativeStackScreenProps<Root, 'Notifications'>) {
  const {source, plants, select} = useScope();
  function open(event: Notice) {
    if (event.source !== source || !plants.some(plant => plant.id === event.plant_id)) return;
    select(event.plant_id);
    const target = notificationRoute(event);
    if (target === 'Device' || target === 'Watering') navigation.navigate(target);
    else navigation.navigate('Tabs', {screen: target});
  }
  return <Inbox reference={route.params?.reference} open={open}/>;
}

function RootApp() {
  const {account, api, generation} = useAuth();
  const [pending, setPending] = useState<Reference>();
  const [ready, setReady] = useState(false);
  useNotificationTaps(setPending);
  useEffect(() => {
    if (pending && account && ready && navigation.isReady()) {
      navigation.navigate('Notifications', {reference: pending});
      setPending(undefined);
    }
  }, [account, pending, ready]);
  useEffect(() => {if (!account) setReady(false);}, [account]);
  if (!account || !api) return <Login/>;
  return <ScopeProvider key={generation}>
    <PushMaintenance/>
    <NavigationContainer ref={navigation} theme={theme} onReady={() => setReady(true)}>
      <Stack.Navigator screenOptions={{headerTintColor: colors.brown, headerBackButtonDisplayMode: 'minimal',
        headerShadowVisible: false, contentStyle: {backgroundColor: colors.background}}}>
        <Stack.Screen name="Tabs" component={MainTabs} options={{
          headerTitle: () => <Logo/>, headerRight: () => <Bell open={() => navigation.navigate('Notifications')}/>,
        }}/>
        <Stack.Screen name="Notifications" component={InboxScreen} options={{title: 'Pusat Notifikasi'}}/>
        <Stack.Screen name="Watering" component={WateringScreen} options={{title: 'Penyiraman'}}/>
        <Stack.Screen name="Device" component={Devices} options={{title: 'Pengaturan Perangkat'}}/>
      </Stack.Navigator>
    </NavigationContainer>
  </ScopeProvider>;
}

export default function App() {
  return <SafeAreaProvider><StatusBar style="dark"/>
    <QueryClientProvider client={queryClient}><SessionProvider><RootApp/></SessionProvider></QueryClientProvider>
  </SafeAreaProvider>;
}
const local = StyleSheet.create({
  logo: {width: 31, height: 31, backgroundColor: colors.brown, borderRadius: 7, alignItems: 'center', justifyContent: 'center'},
  brand: {fontSize: 19, color: colors.ink, fontWeight: '800', letterSpacing: -0.3},
  bell: {width: 44, minHeight: 44, alignItems: 'center', justifyContent: 'center'},
  unread: {position: 'absolute', top: 0, right: 0, backgroundColor: colors.warning,
    color: colors.paper, fontSize: 10, paddingHorizontal: 4, borderRadius: 7, overflow: 'hidden'},
  login: {marginTop: 44, gap: 20, width: '100%', maxWidth: 460, alignSelf: 'center'},
});
