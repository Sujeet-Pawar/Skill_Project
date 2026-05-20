import { Link } from 'react-router-dom'

function ProductCard({ product }) {
  return (
    <Link to={`/product/${product.id}`}>
      <div className="bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow p-4">
        <div className="w-full h-48 bg-gray-200 rounded-md mb-4 flex items-center justify-center">
          <span className="text-gray-400 text-sm">Product Image</span>
        </div>
        <h3 className="font-semibold text-gray-900 truncate">{product.name}</h3>
        <p className="text-sm text-gray-500">{product.category}</p>
        {product.price && (
          <p className="text-lg font-bold text-blue-600 mt-2">${product.price.toFixed(2)}</p>
        )}
      </div>
    </Link>
  )
}

export default ProductCard