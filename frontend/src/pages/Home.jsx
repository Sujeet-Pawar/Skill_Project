import { useState, useEffect } from 'react'
import { getProducts, getSearchRecommendations, logSearch, getSessionRecommendations } from '../services/api'

// Stable ProductCard component
const ProductCard = ({ product, isSelected, onClick, isRec }) => {
  const name = product.name || `Item #${product.id}`
  const brand = product.brand || 'Nexus'
  const category = product.category || 'General'
  const price = product.price || '49.99'
  const rating = product.rating || '4.2'

  return (
    <div 
      onClick={onClick}
      className={`cursor-pointer p-5 rounded-2xl border-2 transition-all transform hover:scale-[1.02] bg-white flex flex-col h-full ${
        isSelected ? 'border-blue-500 shadow-lg ring-2 ring-blue-100' : 'border-gray-50 hover:border-blue-200 hover:shadow-md'
      }`}
    >
      <div className="flex justify-between items-start mb-2">
        <div className="text-[10px] font-bold text-blue-500 uppercase tracking-wider">{brand}</div>
        {isRec && (
           <span className="text-[9px] font-bold bg-orange-50 text-orange-600 px-2 py-0.5 rounded-full uppercase border border-orange-100">
            Inspired
          </span>
        )}
      </div>
      <div className="font-bold text-gray-800 text-sm mb-1 line-clamp-2 flex-grow">{name}</div>
      <div className="text-[10px] text-gray-400 font-medium mb-3 uppercase">{category}</div>
      
      <div className="mt-auto pt-3 border-t border-gray-50 flex items-center justify-between">
        <div className="flex items-center gap-1">
          <span className="text-yellow-400">★</span>
          <span className="text-xs font-bold text-gray-700">{rating}</span>
        </div>
        <div className="text-sm font-black text-gray-900">${price}</div>
      </div>
    </div>
  )
}

function Home() {
  const [selectedProduct, setSelectedProduct] = useState(null)
  const [loading, setLoading] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [unifiedResults, setUnifiedResults] = useState([])
  const [sessionRecs, setSessionRecs] = useState([])
  
  // Persistent Session ID for continuous learning
  const [sessionId] = useState(() => {
    const saved = localStorage.getItem('rec_session_id')
    if (saved) return saved
    const newId = 'session_' + Math.random().toString(36).substr(2, 9)
    localStorage.setItem('rec_session_id', newId)
    return newId
  })

  useEffect(() => {
    // Initial load: Fetch recommendations based on search history
    refreshSessionRecs()
  }, [])

  const refreshSessionRecs = async () => {
    try {
      const res = await getSessionRecommendations(sessionId)
      setSessionRecs(res.data.recommendations)
    } catch (err) {
      console.error('Session learning error:', err)
    }
  }

  const handleSearch = async (e) => {
    if (e) e.preventDefault()
    if (!searchTerm.trim()) return
    
    setLoading(true)
    try {
      // 1. Log search for continuous learning
      await logSearch(sessionId, searchTerm)

      // 2. Fetch direct matches and ML suggestions in parallel
      const [directRes, recRes] = await Promise.all([
        getProducts({ search: searchTerm, limit: 12 }),
        getSearchRecommendations(searchTerm, 12)
      ])

      const directMatches = directRes.data || []
      const recommendations = recRes.data.recommendations || []
      const seenIds = new Set(directMatches.map(p => p.id))
      const uniqueRecommendations = recommendations.filter(p => p && p.id && !seenIds.has(p.id))
      
      setUnifiedResults([...directMatches, ...uniqueRecommendations])
      
      // 3. Update the "Inspired by your Searches" feed
      refreshSessionRecs()
      
      if (directMatches.length > 0) setSelectedProduct(directMatches[0].id)
    } catch (error) {
      console.error(error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-12 pb-20">
      {/* Dynamic Search Header */}
      <section className="bg-gradient-to-br from-gray-900 via-blue-900 to-indigo-950 p-12 rounded-[2.5rem] shadow-2xl text-white relative overflow-hidden">
        <div className="absolute top-0 right-0 w-96 h-96 bg-blue-400/10 rounded-full -mt-24 -mr-24 blur-3xl"></div>
        <div className="relative z-10 max-w-4xl mx-auto text-center">
          <div className="inline-block bg-blue-500/20 px-4 py-1 rounded-full text-xs font-bold text-blue-300 mb-6 uppercase tracking-widest border border-blue-400/20">
            Real-Time Learning Engine Active
          </div>
          <h2 className="text-5xl font-black mb-4 tracking-tighter">AI Discovery</h2>
          <p className="text-blue-200/80 mb-10 text-lg font-medium">The more you search, the better we understand your needs.</p>
          
          <form onSubmit={handleSearch} className="flex gap-4 max-w-2xl mx-auto">
            <div className="flex-1 relative group">
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search for 'Gaming', 'Fitness', 'Home'..."
                className="w-full rounded-2xl px-7 py-6 text-gray-900 focus:outline-none focus:ring-4 focus:ring-blue-500/50 shadow-2xl text-xl transition-all"
              />
              <button type="submit" className="absolute right-4 top-1/2 -translate-y-1/2 bg-blue-600 hover:bg-blue-500 p-4 rounded-xl shadow-lg transition-all group-hover:scale-105">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </button>
            </div>
          </form>
        </div>
      </section>

      {/* SEARCH RESULTS */}
      {unifiedResults.length > 0 && (
        <section className="animate-in fade-in slide-in-from-bottom-6 duration-700">
          <div className="flex items-center justify-between mb-8 px-4 border-l-4 border-blue-600">
            <div>
              <h2 className="text-3xl font-black text-gray-900">Found for "{searchTerm}"</h2>
              <p className="text-gray-500 font-medium">Top matches and related accessories selected by AI.</p>
            </div>
          </div>
          
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-6">
            {unifiedResults.map((p) => (
              <ProductCard 
                key={p.id} 
                product={p} 
                isSelected={selectedProduct === p.id}
                isRec={p.similarity_score && p.similarity_score < 1.0}
                onClick={() => setSelectedProduct(p.id)}
              />
            ))}
          </div>
        </section>
      )}

      {/* CONTINUOUS LEARNING: Recommended for You */}
      {sessionRecs.length > 0 && (
        <section className="bg-blue-50/30 p-10 rounded-[3rem] border border-blue-100/50">
          <div className="flex items-center justify-between mb-10 px-4">
            <div>
              <h2 className="text-3xl font-black text-gray-900 flex items-center gap-3">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-blue-500"></span>
                </span>
                Inspired by your Recent Searches
              </h2>
              <p className="text-gray-500 font-medium mt-1 ml-6 italic">Our AI is learning from your behavior in this session.</p>
            </div>
          </div>
          
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-6">
            {sessionRecs.map((p) => (
              <ProductCard key={p.id} product={p} isRec={true} />
            ))}
          </div>
        </section>
      )}

      {!loading && unifiedResults.length === 0 && searchTerm && (
        <div className="py-24 text-center">
          <div className="text-7xl mb-6 grayscale">📦</div>
          <h3 className="text-2xl font-black text-gray-800 tracking-tight">We couldn't find an exact match</h3>
          <p className="text-gray-500 mt-2 font-medium">But our AI is still learning! Try searching for categories like 'Tech' or 'Lifestyle'.</p>
        </div>
      )}

      {/* High-Tech Loading UI */}
      {loading && (
        <div className="fixed inset-0 bg-gray-900/40 flex items-center justify-center backdrop-blur-md z-50">
          <div className="bg-white px-12 py-10 rounded-[2.5rem] shadow-2xl flex flex-col items-center gap-6">
            <div className="relative">
              <div className="w-16 h-16 border-4 border-blue-100 rounded-full"></div>
              <div className="w-16 h-16 border-4 border-blue-600 border-t-transparent rounded-full animate-spin absolute top-0"></div>
            </div>
            <div className="text-center">
              <div className="font-black text-blue-900 uppercase tracking-widest text-sm">Processing Intent</div>
              <div className="text-[10px] text-gray-400 font-bold mt-1 uppercase tracking-tighter italic">Updating Semantic Profile...</div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Home
