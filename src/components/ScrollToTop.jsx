import React, { useState, useEffect } from "react";

const ScrollToTop = () => {

    const [isVisible, setIsVisible] = useState(false);

    useEffect(() => {
        const toggleVisibility = () => {
            if (window.pageYOffset > 800) {
                setIsVisible(true);
            } else {
                setIsVisible(false);
            }
        };

        window.addEventListener('scroll', toggleVisibility);

        return () => window.removeEventListener('scroll', toggleVisibility);
    }, []);


    const handleClick = () => {
        window.scrollTo({
          top: 0,
          behavior: "smooth"
        });
    };
    
    return (
        <div>
            {isVisible && (
                <button className="ScrollUp" type="button" aria-label="Back to top" onClick={handleClick}>☝️</button>
            )}
        </div>
    );
}

export default ScrollToTop;

