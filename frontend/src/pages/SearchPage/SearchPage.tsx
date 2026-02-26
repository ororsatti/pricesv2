import { useEffect, useState } from 'react'
import { Input } from '../../components/Input/Input'
import './SearchPage.less'
import { useAsyncAction } from '../../hooks/useAsyncAction'
import api from '../../api/api'
import { isEmpty } from '../../utils/utils'
import type { Nullable } from '../../types/types'

export const SearchPage = () => {
    const [searchTerm, setSearchTerm] = useState('')

    const { data, execute, error, loadingState } = useAsyncAction(
        api.products.getSearchProducts
    )

    useEffect(() => {
        if (!isEmpty(searchTerm)) {
            execute(searchTerm, 0)
            console.log(searchTerm)
        }
    }, [searchTerm])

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
                <SearchInput
                    searchTerm={searchTerm}
                    setSearchTerm={setSearchTerm}
                    placeholder="Find any item..."
                    liveOptions={data?.map((op) => ({
                        value: op.name,
                        label: op.name,
                    }))}
                />
                <button type="submit">Search</button>
            </form>
        </div>
    )
}

type Option = { label: string; value: string }
type SearchInputProps = {
    searchTerm: string
    setSearchTerm(value: string): void
    liveOptions?: Option[]
    placeholder?: Nullable<string>
}

const SearchInput = ({
    searchTerm,
    setSearchTerm,
    liveOptions = [],
    placeholder = null,
}: SearchInputProps) => {
    return (
        <div className="search-input__container">
            <Input
                value={searchTerm}
                setValue={setSearchTerm}
                placeholder={placeholder ?? undefined}
            />
            {!isEmpty(searchTerm) && (
                <div className="search-input__suggestions-container">
                    <ul>
                        {liveOptions.map((option) => (
                            <li>{option.label}</li>
                        ))}
                    </ul>
                </div>
            )}
        </div>
    )
}
