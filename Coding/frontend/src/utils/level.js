export const calculateLevel = (diaryCount) => {
    if (diaryCount >= 77) return 5;
    if (diaryCount >= 50) return 4;
    if (diaryCount >= 35) return 3;
    if (diaryCount >= 20) return 2;
    if (diaryCount >= 10) return 1;
    return 0;
};

export const getLevelTitle = (level) => {
    const titles = {
        0: 'Global Seeker',
        1: 'Stepborn Voyager',
        2: 'Neo Voyager',
        3: 'Globe-Talker',
        4: 'Sky-Quilt Dreamer',
        5: 'Global Voyager'
    };
    return titles[level] || 'Global Seeker';
};

export const getLevelProgress = (diaryCount) => {
    if (diaryCount >= 77) return 100;

    let currentMin, nextMin;
    if (diaryCount >= 50) { currentMin = 50; nextMin = 77; }
    else if (diaryCount >= 35) { currentMin = 35; nextMin = 50; }
    else if (diaryCount >= 20) { currentMin = 20; nextMin = 35; }
    else if (diaryCount >= 10) { currentMin = 10; nextMin = 20; }
    else { currentMin = 0; nextMin = 10; }

    const progress = ((diaryCount - currentMin) / (nextMin - currentMin)) * 100;
    return Math.min(100, progress);
};
