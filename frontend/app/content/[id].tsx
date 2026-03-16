import { View, Text, StyleSheet, ScrollView, Image, TouchableOpacity, ActivityIndicator, Alert } from 'react-native';
import { useState, useEffect } from 'react';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { useAuthStore } from '../../store/authStore';
import api from '../../utils/api';
import { Ionicons } from '@expo/vector-icons';

interface Content {
  _id: string;
  title: string;
  description: string;
  category: string;
  thumbnail: string;
  contentUrl: string;
  price: number;
  creatorName: string;
  sales: number;
  creatorId: string;
}

export default function ContentDetail() {
  const router = useRouter();
  const { id } = useLocalSearchParams();
  const user = useAuthStore((state) => state.user);
  
  const [content, setContent] = useState<Content | null>(null);
  const [loading, setLoading] = useState(true);
  const [purchasing, setPurchasing] = useState(false);
  const [purchased, setPurchased] = useState(false);

  useEffect(() => {
    loadContent();
    checkPurchase();
  }, []);

  const loadContent = async () => {
    try {
      const response = await api.get(`/content/${id}`);
      setContent(response.data);
    } catch (error) {
      Alert.alert('Error', 'Failed to load content');
      router.back();
    } finally {
      setLoading(false);
    }
  };

  const checkPurchase = async () => {
    try {
      const response = await api.get(`/purchase/check/${id}`);
      setPurchased(response.data.purchased);
    } catch (error) {
      console.error('Error checking purchase:', error);
    }
  };

  const handlePurchase = async () => {
    if (!content) return;

    Alert.alert(
      'Confirm Purchase',
      `Buy "${content.title}" for ₹${content.price}?`,
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Buy Now',
          onPress: async () => {
            setPurchasing(true);
            try {
              await api.post('/purchase/buy', { contentId: id });
              Alert.alert('Success', 'Content purchased successfully!', [
                { text: 'Watch Now', onPress: () => router.push(`/watch/${id}`) },
              ]);
              setPurchased(true);
            } catch (error: any) {
              Alert.alert('Purchase Failed', error.response?.data?.detail || 'Something went wrong');
            } finally {
              setPurchasing(false);
            }
          },
        },
      ]
    );
  };

  const handleEdit = () => {
    router.push(`/edit/${id}`);
  };

  const handleDelete = () => {
    Alert.alert(
      'Delete Content',
      'Are you sure you want to delete this content?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => {
            try {
              await api.delete(`/content/${id}`);
              Alert.alert('Success', 'Content deleted', [
                { text: 'OK', onPress: () => router.back() },
              ]);
            } catch (error) {
              Alert.alert('Error', 'Failed to delete content');
            }
          },
        },
      ]
    );
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#6366F1" />
      </View>
    );
  }

  if (!content) return null;

  const isOwner = user?._id === content.creatorId;

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()}>
          <Ionicons name="arrow-back" size={24} color="#FFFFFF" />
        </TouchableOpacity>
        {isOwner && (
          <View style={styles.headerActions}>
            <TouchableOpacity style={styles.iconButton} onPress={handleEdit}>
              <Ionicons name="create" size={24} color="#FFFFFF" />
            </TouchableOpacity>
            <TouchableOpacity style={styles.iconButton} onPress={handleDelete}>
              <Ionicons name="trash" size={24} color="#FFFFFF" />
            </TouchableOpacity>
          </View>
        )}
      </View>

      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        <Image source={{ uri: content.thumbnail }} style={styles.thumbnail} />

        <View style={styles.infoContainer}>
          <View style={styles.categoryBadge}>
            <Text style={styles.categoryBadgeText}>{content.category}</Text>
          </View>

          <Text style={styles.title}>{content.title}</Text>

          <View style={styles.metaRow}>
            <View style={styles.metaItem}>
              <Ionicons name="person" size={16} color="#6B7280" />
              <Text style={styles.metaText}>{content.creatorName}</Text>
            </View>
            <View style={styles.metaItem}>
              <Ionicons name="cart" size={16} color="#6B7280" />
              <Text style={styles.metaText}>{content.sales} sales</Text>
            </View>
          </View>

          <View style={styles.priceContainer}>
            <Text style={styles.priceLabel}>Price</Text>
            <Text style={styles.price}>₹{content.price}</Text>
          </View>

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Description</Text>
            <Text style={styles.description}>{content.description}</Text>
          </View>
        </View>
      </ScrollView>

      {!isOwner && (
        <View style={styles.footer}>
          {purchased ? (
            <TouchableOpacity 
              style={styles.watchButton}
              onPress={() => router.push(`/watch/${id}`)}
            >
              <Ionicons name="play-circle" size={24} color="#FFFFFF" />
              <Text style={styles.buttonText}>Watch Now</Text>
            </TouchableOpacity>
          ) : (
            <TouchableOpacity 
              style={[styles.buyButton, purchasing && styles.buttonDisabled]}
              onPress={handlePurchase}
              disabled={purchasing}
            >
              <Text style={styles.buttonText}>
                {purchasing ? 'Processing...' : `Buy for ₹${content.price}`}
              </Text>
            </TouchableOpacity>
          )}
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F9FAFB',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#F9FAFB',
  },
  header: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 24,
    paddingTop: 60,
    paddingBottom: 16,
    zIndex: 10,
    backgroundColor: 'rgba(0,0,0,0.5)',
  },
  headerActions: {
    flexDirection: 'row',
    gap: 16,
  },
  iconButton: {
    width: 40,
    height: 40,
    alignItems: 'center',
    justifyContent: 'center',
  },
  content: {
    flex: 1,
  },
  thumbnail: {
    width: '100%',
    height: 250,
    backgroundColor: '#E5E7EB',
  },
  infoContainer: {
    padding: 24,
  },
  categoryBadge: {
    backgroundColor: '#EEF2FF',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
    alignSelf: 'flex-start',
    marginBottom: 12,
  },
  categoryBadgeText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#6366F1',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#111827',
    marginBottom: 16,
  },
  metaRow: {
    flexDirection: 'row',
    gap: 24,
    marginBottom: 24,
  },
  metaItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  metaText: {
    fontSize: 14,
    color: '#6B7280',
  },
  priceContainer: {
    backgroundColor: '#F0FDF4',
    padding: 16,
    borderRadius: 12,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 24,
  },
  priceLabel: {
    fontSize: 16,
    color: '#6B7280',
  },
  price: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#10B981',
  },
  section: {
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#111827',
    marginBottom: 12,
  },
  description: {
    fontSize: 16,
    color: '#6B7280',
    lineHeight: 24,
  },
  footer: {
    padding: 24,
    paddingBottom: 40,
    backgroundColor: '#FFFFFF',
    borderTopWidth: 1,
    borderTopColor: '#E5E7EB',
  },
  buyButton: {
    backgroundColor: '#6366F1',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  watchButton: {
    backgroundColor: '#10B981',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
    flexDirection: 'row',
    justifyContent: 'center',
    gap: 8,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: '#FFFFFF',
    fontSize: 18,
    fontWeight: '600',
  },
});
