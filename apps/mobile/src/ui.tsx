import React, {useEffect, useState} from 'react';
import {ActivityIndicator, Pressable, RefreshControl, ScrollView, StyleSheet, Text, TextInput, View, type TextInputProps} from 'react-native';
import Ionicons from '@expo/vector-icons/Ionicons';
import {useIsFocused} from '@react-navigation/native';
import {useQuery} from '@tanstack/react-query';
import {explain, plantUrl} from './api';
import {useAuth, useScope} from './state';

export const colors = {background: '#f5f3ef', paper: '#fdfcf9', white: '#fff', ink: '#2d2b29',
  muted: '#746f66', separator: '#e7e2d8', brown: '#504638', dark: '#332f2b',
  champagne: '#ead5a5', pale: '#f1e9d8', warning: '#884921', danger: '#943532', success: '#3d6050'};
export type IconName = React.ComponentProps<typeof Ionicons>['name'];
export const styles = StyleSheet.create({
  page: {flex: 1, backgroundColor: colors.background},
  content: {padding: 16, paddingBottom: 28, gap: 12},
  card: {padding: 15, backgroundColor: colors.white, borderWidth: 1, borderColor: colors.separator, borderRadius: 14, gap: 9},
  row: {flexDirection: 'row', alignItems: 'center', gap: 10},
  wrap: {flexDirection: 'row', alignItems: 'center', flexWrap: 'wrap', gap: 8},
  grow: {flex: 1, minWidth: 0},
  title: {color: colors.ink, fontSize: 26, fontWeight: '800', letterSpacing: -0.6},
  heading: {color: colors.ink, fontSize: 17, fontWeight: '700'},
  text: {color: colors.ink, fontSize: 15},
  muted: {color: colors.muted, fontSize: 13},
  value: {color: colors.ink, fontSize: 21, fontWeight: '800'},
  badge: {paddingVertical: 4, paddingHorizontal: 8, fontSize: 12, fontWeight: '700', color: colors.brown,
    backgroundColor: colors.pale, borderRadius: 5, alignSelf: 'flex-start', overflow: 'hidden'},
  symbol: {width: 36, height: 36, backgroundColor: colors.pale, borderRadius: 9, alignItems: 'center', justifyContent: 'center'},
  error: {color: colors.danger, fontSize: 14},
  input: {borderWidth: 1, borderColor: colors.separator, borderRadius: 9, minHeight: 48,
    paddingHorizontal: 12, paddingVertical: 9, color: colors.ink, backgroundColor: colors.white, fontSize: 16},
});

export function Page({children, refresh, loading}: {children: React.ReactNode; refresh?: () => void; loading?: boolean}) {
  const [manual, setManual] = useState(false);
  useEffect(() => {if (!loading) setManual(false);}, [loading]);
  return <ScrollView style={styles.page} contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled"
    refreshControl={refresh ? <RefreshControl refreshing={manual && !!loading} onRefresh={() => {
      setManual(true);
      refresh();
    }} tintColor={colors.brown}/> : undefined}>
    {children}
  </ScrollView>;
}

export function Action({label, onPress, icon, secondary, disabled}: {
  label: string; onPress: () => void; icon?: IconName; secondary?: boolean; disabled?: boolean;
}) {
  const foreground = secondary ? colors.brown : colors.paper;
  return <Pressable accessibilityRole="button" accessibilityState={{disabled}} disabled={disabled} onPress={onPress}
    style={({pressed}) => ({alignSelf: 'flex-start', minHeight: 48, flexShrink: 1, paddingHorizontal: 13,
      paddingVertical: 8, borderRadius: 9, flexDirection: 'row', alignItems: 'center', gap: 7,
      backgroundColor: secondary ? colors.pale : colors.brown, opacity: disabled ? 0.5 : pressed ? 0.75 : 1})}>
    {icon && <Ionicons name={icon} size={17} color={foreground}/>}
    <Text style={{color: foreground, fontWeight: '700', flexShrink: 1}}>{label}</Text>
  </Pressable>;
}

export function Field({label, ...props}: TextInputProps & {label: string}) {
  return <View style={{gap: 5}}><Text style={styles.text}>{label}</Text>
    <TextInput selectionColor={colors.brown} placeholderTextColor={colors.muted} accessibilityLabel={label} {...props} style={styles.input}/>
  </View>;
}

export function Problem({error, retry}: {error: unknown; retry?: () => void}) {
  if (!error) return null;
  return <View style={styles.card}><Text accessibilityRole="alert" style={styles.error}>{explain(error)}</Text>
    <Text style={styles.muted}>Data yang sudah dimuat mungkin tidak mutakhir.</Text>
    {retry && <Action secondary label="Coba lagi" onPress={retry}/>}
  </View>;
}

export function Waiting() {
  return <ActivityIndicator accessibilityLabel="Memuat" color={colors.brown} style={{padding: 12}}/>;
}

export function PlantChoice({showMode = true}: {showMode?: boolean}) {
  const {plant, plants, pending, error, select, refresh, source} = useScope();
  return <><Problem error={error} retry={refresh}/>
    {pending && <Waiting/>}
    {!pending && !plant && !error && <Text style={styles.muted}>Belum ada tanaman aktif. Tambahkan tanaman melalui backend.</Text>}
    {plants.length > 1 && <View style={styles.wrap}>
      {plants.map(item => <Action key={item.id} label={item.name} secondary={plant?.id !== item.id} onPress={() => select(item.id)}/>)}
    </View>}
    {showMode && source && <Text style={styles.badge}>{source}</Text>}
  </>;
}

export function usePlantQuery<T>(part: string, poll = true, plantOverride?: number) {
  const {api, generation} = useAuth();
  const {plant, source, interval} = useScope();
  const focused = useIsFocused();
  const plantId = plantOverride ?? plant?.id;
  return useQuery({queryKey: ['plant', generation, source, plantId, part],
    enabled: !!api && !!source && !!plantId,
    queryFn: ({signal}) => api!<T>(plantUrl(plantId!, part), {signal}),
    refetchInterval: focused && poll ? interval : false});
}

export function useAccountQuery<T>(path: string, poll = true) {
  const {api, generation} = useAuth();
  const {source, interval} = useScope();
  const focused = useIsFocused();
  return useQuery({queryKey: ['account', generation, source, path], enabled: !!api && !!source && !!path,
    queryFn: ({signal}) => api!<T>(path, {signal}), refetchInterval: poll && focused ? interval : false});
}
