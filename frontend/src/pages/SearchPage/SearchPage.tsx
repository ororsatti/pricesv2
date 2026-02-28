import { useEffect, useMemo, useState } from 'react'
import { useAsyncAction } from '../../hooks/useAsyncAction'
import api from '../../api/api'
import { debounce, isEmpty } from '../../utils/utils'
import { SearchInput } from './SearchInput/SearchInput'

import './SearchPage.less'
import { isLoading } from '../../types/LoadingState'

export const SearchPage = () => {
    const [searchTerm, setSearchTerm] = useState('')

    const { data, execute, error, loadingState } = useAsyncAction(
        api.products.getSearchProducts
    )
    const searchDebounced = useMemo(() => {
        return debounce(execute, 200)
    }, [execute])

    useEffect(() => {
        if (!isEmpty(searchTerm)) {
            searchDebounced(searchTerm, 0)
        }
    }, [searchTerm, searchDebounced])

    return (
        <div className="search-page__container">
            <div className="search-page__title">PRICES</div>
            <form
                className="search-page__search-container"
                onSubmit={(e) => {
                    e.preventDefault()
                }}
            >
                <SearchInput
                    searchTerm={searchTerm}
                    setSearchTerm={setSearchTerm}
                    placeholder="Find any item..."
                    suggestions={data?.map((op) => ({
                        value: op.name,
                        label: op.name,
                        description: op.manufacturer,
                    }))}
                    loadingSuggestions={isLoading(loadingState)}
                    suggestionsError={error}
                />
                <button type="submit">Search</button>
            </form>
        </div>
    )
}
