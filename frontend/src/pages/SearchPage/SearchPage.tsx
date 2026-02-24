import { useState } from 'react'
import { Input } from '../../components/Input/Input'
import './SearchPage.less'

export const SearchPage = () => {
    const [searchInput, setSearchInput] = useState('')

    return (
        <div className="search-page__container">
            <div className="search-page__title">PRICES</div>
            <form
                className="search-page__search-container"
                onSubmit={(e) => {
                    e.preventDefault()
                    console.log('WHAT THE UFCK')
                }}
            >
                <Input
                    value={searchInput}
                    setValue={setSearchInput}
                    placeholder="Find any item..."
                />
                <button type="submit">Search</button>
            </form>
        </div>
    )
}
