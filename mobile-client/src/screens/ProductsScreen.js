import { useEffect, useState } from "react";
import { 
  View, Text, FlatList, ActivityIndicator, 
  StyleSheet, Image, RefreshControl 
} from "react-native";
import api from "../api/client";

export default function ProductsScreen() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState(null);

  // CORRECT URL TRANSFORMATION FUNCTION
  const transformMinioUrl = (url) => {
    if (!url) return null;
    
    console.log("Original URL:", url);
    
    // IMPORTANT: The URL from API is: http://minio:9000/ecommerce/products/hoodie.jpg
    // We need to transform it to work through ngrok
    
    // Try different transformations - we'll find which one works
    const transformed = url
      .replace('http://minio:9000', 'https://overhelpfully-unerasing-brendon.ngrok-free.dev/minio');
    
    console.log("Transformed URL:", transformed);
    return transformed;
  };

  const fetchProducts = () => {
    setLoading(true);
    setError(null);
    
    console.log("Fetching products from:", api.defaults.baseURL);
    
    api.get("products/")
      .then((res) => {
        console.log("✅ API Success - Products count:", res.data?.length);
        
        if (res.data && res.data.length > 0) {
          console.log("Sample API data:", {
            name: res.data[0].name,
            original_url: res.data[0].image_url,
            price: res.data[0].price
          });
        }
        
        // Transform image URLs
        const transformedProducts = res.data.map(product => ({
          ...product,
          image_url: transformMinioUrl(product.image_url),
        }));
        
        setProducts(transformedProducts);
      })
      .catch((err) => {
        console.error("❌ API Error Details:", {
          status: err?.response?.status,
          message: err?.message,
          url: err?.config?.url
        });
        setError(`Failed to load products. Check connection.`);
      })
      .finally(() => {
        setLoading(false);
        setRefreshing(false);
      });
  };

  useEffect(() => {
    fetchProducts();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchProducts();
  };

  if (loading && !refreshing) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#0000ff" />
        <Text style={styles.loadingText}>Loading products...</Text>
      </View>
    );
  }

  if (error) {
    return (
      <View style={styles.center}>
        <Text style={styles.errorText}>{error}</Text>
        <Text style={styles.retryText} onPress={fetchProducts}>
          Tap to retry
        </Text>
      </View>
    );
  }

  const renderProduct = ({ item }) => (
    <View style={styles.productCard}>
      {/* Image with fallback */}
      <Image 
        source={{ 
          uri: item.image_url || 'https://via.placeholder.com/80x80/cccccc/969696?text=No+Image'
        }} 
        style={styles.productImage}
        resizeMode="cover"
        onError={(e) => {
          console.log(`❌ Image failed: ${item.name}`, item.image_url);
        }}
        onLoad={() => {
          console.log(`✅ Image loaded: ${item.name}`);
        }}
      />
      
      <View style={styles.productInfo}>
        <Text style={styles.productName}>{item.name}</Text>
        <Text style={styles.productPrice}>₹{item.price}</Text>
        <Text style={styles.productSku}>SKU: {item.sku}</Text>
        <Text style={styles.productStock}>Stock: {item.stock} units</Text>
        
        {/* Debug URL - Shows what URL is being used */}
        <Text style={styles.debugText} numberOfLines={1}>
          URL: {item.image_url?.substring(0, 40) || 'No URL'}...
        </Text>
      </View>
    </View>
  );

  return (
    <FlatList
      data={products}
      keyExtractor={(item) => item.id.toString()}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
      ListEmptyComponent={
        <View style={styles.center}>
          <Text style={styles.emptyText}>No products available</Text>
          <Text style={styles.retryText} onPress={fetchProducts}>
            Tap to refresh
          </Text>
        </View>
      }
      renderItem={renderProduct}
      contentContainerStyle={styles.listContainer}
    />
  );
}

const styles = StyleSheet.create({
  center: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  loadingText: {
    marginTop: 10,
    fontSize: 16,
    color: '#666',
  },
  errorText: {
    fontSize: 16,
    color: 'red',
    textAlign: 'center',
    marginBottom: 10,
  },
  retryText: {
    fontSize: 14,
    color: 'blue',
    marginTop: 10,
    textDecorationLine: 'underline',
  },
  emptyText: {
    fontSize: 16,
    color: '#666',
    textAlign: 'center',
  },
  listContainer: {
    padding: 10,
  },
  productCard: {
    flexDirection: 'row',
    backgroundColor: 'white',
    borderRadius: 8,
    marginBottom: 10,
    padding: 10,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 2,
  },
  productImage: {
    width: 80,
    height: 80,
    borderRadius: 8,
    marginRight: 10,
    backgroundColor: '#f0f0f0',
  },
  productInfo: {
    flex: 1,
    justifyContent: 'center',
  },
  productName: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  productPrice: {
    fontSize: 14,
    color: '#2ecc71',
    fontWeight: '600',
    marginBottom: 4,
  },
  productSku: {
    fontSize: 12,
    color: '#7f8c8d',
    marginBottom: 4,
  },
  productStock: {
    fontSize: 12,
    color: '#3498db',
    marginBottom: 4,
  },
  debugText: {
    fontSize: 9,
    color: '#888',
    fontFamily: 'monospace',
    marginTop: 2,
  },
});