import { View, Text, StyleSheet, TouchableOpacity, ActivityIndicator, Alert, Linking } from 'react-native';
import { useState, useEffect } from 'react';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { WebView } from 'react-native-webview';
import api from '../../utils/api';
import { Ionicons } from '@expo/vector-icons';

interface Content {
  _id: string;
  title: string;
  contentUrl: string;
}

export default function WatchContent() {
  const router = useRouter();
  const { id } = useLocalSearchParams();
  
  const [content, setContent] = useState<Content | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadContent();
  }, []);

  const loadContent = async () => {
    try {
      // First check if purchased
      const purchaseCheck = await api.get(`/purchase/check/${id}`);
      
      if (!purchaseCheck.data.purchased) {
        Alert.alert('Access Denied', 'You need to purchase this content first', [
          { text: 'OK', onPress: () => router.back() },
        ]);
        return;
      }

      // Load content details
      const response = await api.get(`/content/${id}`);
      setContent(response.data);
    } catch (error) {
      Alert.alert('Error', 'Failed to load content', [
        { text: 'OK', onPress: () => router.back() },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const openInBrowser = () => {
    if (content?.contentUrl) {
      Linking.openURL(content.contentUrl);
    }
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#6366F1" />
      </View>
    );
  }

  if (!content) return null;

  // Check if YouTube URL
  const isYouTube = content.contentUrl.includes('youtube.com') || content.contentUrl.includes('youtu.be');
  
  // Extract YouTube video ID and create embed URL
  let embedUrl = content.contentUrl;
  if (isYouTube) {
    const videoId = content.contentUrl.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\s]+)/)?.[1];
    if (videoId) {
      embedUrl = `https://www.youtube.com/embed/${videoId}`;
    }
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()}>
          <Ionicons name="arrow-back" size={24} color="#111827" />
        </TouchableOpacity>
        <Text style={styles.headerTitle} numberOfLines={1}>{content.title}</Text>
        <TouchableOpacity onPress={openInBrowser}>
          <Ionicons name="open-outline" size={24} color="#111827" />
        </TouchableOpacity>
      </View>

      <View style={styles.videoContainer}>
        {isYouTube ? (
          <WebView
            source={{ uri: embedUrl }}
            style={styles.webview}
            allowsFullscreenVideo
            mediaPlaybackRequiresUserAction={false}
          />
        ) : (
          <View style={styles.placeholderContainer}>
            <Ionicons name="play-circle" size={64} color="#D1D5DB" />
            <Text style={styles.placeholderText}>Video Player</Text>
            <Text style={styles.placeholderSubtext}>Tap the button below to open in browser</Text>
            <TouchableOpacity style={styles.openButton} onPress={openInBrowser}>
              <Ionicons name="open-outline" size={20} color="#FFFFFF" />
              <Text style={styles.openButtonText}>Open in Browser</Text>
            </TouchableOpacity>
          </View>
        )}
      </View>

      <View style={styles.info}>
        <Ionicons name="information-circle" size={20} color="#6366F1" />
        <Text style={styles.infoText}>
          This is your purchased content. You have lifetime access.
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000000',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#000000',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 24,
    paddingTop: 60,
    paddingBottom: 16,
    backgroundColor: '#FFFFFF',
  },
  headerTitle: {
    flex: 1,
    fontSize: 18,
    fontWeight: '600',
    color: '#111827',
    marginHorizontal: 16,
  },
  videoContainer: {
    flex: 1,
    backgroundColor: '#000000',
  },
  webview: {
    flex: 1,
  },
  placeholderContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    padding: 24,
  },
  placeholderText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#FFFFFF',
    marginTop: 16,
  },
  placeholderSubtext: {
    fontSize: 14,
    color: '#9CA3AF',
    marginTop: 8,
    textAlign: 'center',
  },
  openButton: {
    flexDirection: 'row',
    backgroundColor: '#6366F1',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 12,
    alignItems: 'center',
    gap: 8,
    marginTop: 24,
  },
  openButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
  info: {
    flexDirection: 'row',
    backgroundColor: '#EEF2FF',
    paddingHorizontal: 16,
    paddingVertical: 12,
    alignItems: 'center',
    gap: 8,
  },
  infoText: {
    flex: 1,
    fontSize: 14,
    color: '#6366F1',
  },
});
