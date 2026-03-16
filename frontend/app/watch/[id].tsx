import { View, Text, StyleSheet, TouchableOpacity, ActivityIndicator, Alert, Linking } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { useState, useEffect } from 'react';
import { useRouter, useLocalSearchParams } from 'expo-router';
import api from '../../utils/api';
import { Ionicons } from '@expo/vector-icons';
import * as Clipboard from 'expo-clipboard';

interface Content {
  _id: string;
  title: string;
  telegramGroupLink: string;
  memberCount: number;
}

export default function WatchContent() {
  const router = useRouter();
  const { id } = useLocalSearchParams();
  
  const [content, setContent] = useState<Content | null>(null);
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    loadContent();
  }, []);

  const loadContent = async () => {
    try {
      // First check if purchased
      const purchaseCheck = await api.get(`/purchase/check/${id}`);
      
      if (!purchaseCheck.data.purchased) {
        Alert.alert('Access Denied', 'You need to purchase this group first', [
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

  const joinTelegram = () => {
    if (content?.telegramGroupLink) {
      Linking.openURL(content.telegramGroupLink);
    }
  };

  const copyLink = async () => {
    if (content?.telegramGroupLink) {
      await Clipboard.setStringAsync(content.telegramGroupLink);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  if (loading) {
    return (
      <LinearGradient
        colors={['#1E1B4B', '#312E81']}
        style={styles.centerContainer}
      >
        <ActivityIndicator size=\"large\" color=\"#8B5CF6\" />
      </LinearGradient>
    );
  }

  if (!content) return null;

  return (
    <LinearGradient
      colors={['#1E1B4B', '#312E81', '#4C1D95']}
      style={styles.container}
    >
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()}>
          <Ionicons name=\"arrow-back\" size={24} color=\"#FFFFFF\" />
        </TouchableOpacity>
        <Text style={styles.headerTitle} numberOfLines={1}>{content.title}</Text>
        <View style={{ width: 24 }} />
      </View>

      <View style={styles.content}>
        <View style={styles.iconContainer}>
          <LinearGradient
            colors={['#8B5CF6', '#7C3AED']}
            style={styles.iconGradient}
          >
            <Ionicons name=\"paper-plane\" size={64} color=\"#FFFFFF\" />
          </LinearGradient>
        </View>

        <Text style={styles.title}>Welcome to Premium Group!</Text>
        <Text style={styles.subtitle}>Your exclusive Telegram community awaits</Text>

        <View style={styles.infoCard}>
          <View style={styles.infoRow}>
            <Ionicons name=\"people\" size={24} color=\"#8B5CF6\" />
            <Text style={styles.infoText}>{content.memberCount}+ Members</Text>
          </View>
          <View style={styles.infoRow}>
            <Ionicons name=\"checkmark-circle\" size={24} color=\"#10B981\" />
            <Text style={styles.infoText}>Verified Group</Text>
          </View>
          <View style={styles.infoRow}>
            <Ionicons name=\"lock-closed\" size={24} color=\"#8B5CF6\" />
            <Text style={styles.infoText}>Lifetime Access</Text>
          </View>
        </View>

        <View style={styles.linkCard}>
          <Text style={styles.linkLabel}>Your Invite Link:</Text>
          <View style={styles.linkContainer}>
            <Text style={styles.linkText} numberOfLines={1}>
              {content.telegramGroupLink}
            </Text>
            <TouchableOpacity onPress={copyLink} style={styles.copyButton}>
              <Ionicons 
                name={copied ? \"checkmark\" : \"copy\"} 
                size={20} 
                color={copied ? \"#10B981\" : \"#8B5CF6\"} 
              />
            </TouchableOpacity>
          </View>
        </View>

        <View style={styles.instructions}>
          <Text style={styles.instructionsTitle}>How to Join:</Text>
          <View style={styles.step}>
            <View style={styles.stepNumber}>
              <Text style={styles.stepNumberText}>1</Text>
            </View>
            <Text style={styles.stepText}>Tap the \"Join Telegram Group\" button below</Text>
          </View>
          <View style={styles.step}>
            <View style={styles.stepNumber}>
              <Text style={styles.stepNumberText}>2</Text>
            </View>
            <Text style={styles.stepText}>Telegram app will open automatically</Text>
          </View>
          <View style={styles.step}>
            <View style={styles.stepNumber}>
              <Text style={styles.stepNumberText}>3</Text>
            </View>
            <Text style={styles.stepText}>Click \"Join Group\" to get access</Text>
          </View>
        </View>
      </View>

      <View style={styles.footer}>
        <TouchableOpacity style={styles.joinButton} onPress={joinTelegram}>
          <LinearGradient
            colors={['#8B5CF6', '#7C3AED']}
            style={styles.buttonGradient}
          >
            <Ionicons name=\"paper-plane\" size={24} color=\"#FFFFFF\" />
            <Text style={styles.joinButtonText}>Join Telegram Group</Text>
          </LinearGradient>
        </TouchableOpacity>

        <View style={styles.securityNote}>
          <Ionicons name=\"shield-checkmark\" size={16} color=\"#A78BFA\" />
          <Text style={styles.securityText}>
            Secure • Verified • Lifetime Access
          </Text>
        </View>
      </View>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 24,
    paddingTop: 60,
    paddingBottom: 20,
  },
  headerTitle: {
    flex: 1,
    fontSize: 18,
    fontWeight: '600',
    color: '#FFFFFF',
    marginHorizontal: 16,
    textAlign: 'center',
  },
  content: {
    flex: 1,
    paddingHorizontal: 24,
    paddingTop: 20,
  },
  iconContainer: {
    alignSelf: 'center',
    marginBottom: 24,
  },
  iconGradient: {
    width: 120,
    height: 120,
    borderRadius: 30,
    justifyContent: 'center',
    alignItems: 'center',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#FFFFFF',
    textAlign: 'center',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 16,
    color: '#C4B5FD',
    textAlign: 'center',
    marginBottom: 32,
  },
  infoCard: {
    backgroundColor: 'rgba(255,255,255,0.1)',
    borderRadius: 16,
    padding: 20,
    gap: 16,
    marginBottom: 24,
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  infoText: {
    fontSize: 16,
    color: '#E9D5FF',
    fontWeight: '500',
  },
  linkCard: {
    backgroundColor: 'rgba(139,92,246,0.2)',
    borderRadius: 16,
    padding: 20,
    marginBottom: 24,
    borderWidth: 1,
    borderColor: 'rgba(139,92,246,0.3)',
  },
  linkLabel: {
    fontSize: 14,
    color: '#C4B5FD',
    marginBottom: 12,
    fontWeight: '600',
  },
  linkContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(255,255,255,0.1)',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 12,
    gap: 12,
  },
  linkText: {
    flex: 1,
    fontSize: 14,
    color: '#FFFFFF',
    fontFamily: 'monospace',
  },
  copyButton: {
    padding: 8,
  },
  instructions: {
    gap: 16,
  },
  instructionsTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#FFFFFF',
    marginBottom: 8,
  },
  step: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
  },
  stepNumber: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: 'rgba(139,92,246,0.3)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  stepNumberText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#FFFFFF',
  },
  stepText: {
    flex: 1,
    fontSize: 15,
    color: '#E9D5FF',
  },
  footer: {
    padding: 24,
    paddingBottom: 40,
  },
  joinButton: {
    borderRadius: 16,
    overflow: 'hidden',
    marginBottom: 16,
  },
  buttonGradient: {
    flexDirection: 'row',
    paddingVertical: 18,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 12,
  },
  joinButtonText: {
    color: '#FFFFFF',
    fontSize: 18,
    fontWeight: '700',
  },
  securityNote: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  securityText: {
    fontSize: 14,
    color: '#A78BFA',
  },
});
